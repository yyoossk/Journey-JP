"""能力の画面（つよさをみる）の見出しの画像（Name・Type・Trainer・Nature・Ability）を日本語にする。

見出しは BG の画像（tANS で圧縮した字の絵と配置図）で、元の絵は ROM からそのまま読めない。そこで
・日本語の見出しの字の絵を新しく 0x180 番から作り、VRAM 0x0600B000 へ LZ77 で展開する
・配置図の展開（bl 0x81221D4(src, dest)）の後で、見出しの所の番号を新しい字の絵に書きかえる（左右の反転は消し、パレットは残す）
見出しの地（背景の色 4・区切り線の色 5）は元の絵を見て下の PAGES に書いた。
アドレスは Journey v1.0.4（roms/journey_v104.gba）のもの（絵・配置図・フォントの中身は v1.0.1 と同じ）。"""
import bisect
import struct
from lz77 import compress
from asm import assemble

FONT = 0x74D63C           # 日本語の小さいフォント（8x16、2bpp、1 行 16 字で 上 0x100・下 0x100）
TILE0 = 0x181             # 新しい字の絵の番号（VRAM 0x0600B020）。0x180 はコンテストのグラフの青い絵なので使わない
VRAM = 0x0600B020
CALL = 0x2714E6           # bl 0x81221D4（配置図を展開）の一つ。飛び先はここから届く所に置く
DECOMP = 0x081221D5       # DecompressDataWithHeaderWram（v1.0.1 では 0x8145D34）
DECOMP_OFF = DECOMP - 0x08000001

# 配置図（ROM の場所）→ [(上の行, 左の列, 列の数, 日本語, 字の上の端, 区切り線の行)]
#   見出しの中は 16 行（上の行の 8 + 下の行の 8）。日本語の字は 16 行のうち 2〜11 行目に絵がある
PAGES = {
    0xFB1100: [(4, 1, 4, 'なまえ', -1, 12), (6, 1, 4, 'タイプ', -1, 12),
                (8, 1, 4, 'おや', -1, 12), (10, 1, 4, 'せいかく', -1, 12)],
    0xFB0EF8: [(11, 1, 4, 'とくせい', 2, 0)],
    0xFB01A4: [(15, 0, 4, 'いりょく', 2, None, 3, 7), (18, 0, 4, 'めいちゅう', 0, None, 1, 6)],   # 技のくわしい所（BG1）
}
# 見出しの外にはみ出していた英語の字の所（配置図の 行, 列 → 字の絵の番号）
EXTRA = {0xFB1100: [(8, 5, 0x44)]}      # Trainer の r → 何もない右はし
BG, SEP, FG, SHADOW = 4, 5, 6, 5


def glyph(d, code):
    """16 行 × 8 の 0（地）・1（字）・2（かげ）"""
    top = FONT + 0x200 * (code >> 4) + 0x10 * (code & 15)
    rows = []
    for half in (top, top + 0x100):
        for y in range(8):
            v = struct.unpack_from('<H', d, half + 2 * y)[0]
            rows.append([(v >> (2 * (7 - x))) & 3 for x in range(8)])
    return rows


def box_tiles(d, codes, ncols, ytop, sep_row, x0=None, adv=None):
    w = ncols * 8
    px = [[BG] * w for _ in range(16)]
    if sep_row is not None:
        px[sep_row] = [SEP] * w
    if adv is None:
        adv = 8 if 8 * len(codes) <= w else 6       # 入りきらないときは字の間をつめる
    if x0 is None:
        x0 = (w - adv * (len(codes) - 1) - 7) // 2
    for i, c in enumerate(codes):
        g = glyph(d, c)
        for y in range(16):
            yy = y + ytop
            if 0 <= yy < 16 and yy != sep_row:
                for x in range(8):
                    xx = x0 + adv * i + x
                    if g[y][x] and 0 <= xx < w and (g[y][x] == 1 or px[yy][xx] != FG):
                        px[yy][xx] = FG if g[y][x] == 1 else SHADOW
    out = bytearray()
    for row in (0, 8):
        for t in range(ncols):
            for y in range(8):
                for x in range(0, 8, 2):
                    out.append(px[row + y][t * 8 + x] | (px[row + y][t * 8 + x + 1] << 4))
    return bytes(out)


def bl(src, dst):
    off = (dst - (src + 4)) >> 1
    assert -0x200000 <= off < 0x200000
    hi = 0xF000 | ((off >> 11) & 0x7FF)
    lo = 0xF800 | (off & 0x7FF)
    return struct.pack('<HH', hi, lo)


def find_free(tw, lo, hi, size):
    """文の書きかえで余った FF の所（だれも指していない）"""
    d = tw.r.d
    i = lo
    while True:
        i = d.find(b'\xff' * (size + 8), i, hi)
        if i < 0:
            return None
        s = (i + 4 + 3) & ~3
        j = bisect.bisect_left(tw.starts, i)
        # 英語版でも FF だった所（v1.0.4 には 絵・パレットの中に FF の並びがある）は使わない。
        # 文の書きかえで あいた所（英語版では文があった所）だけを使う
        if (j >= len(tw.starts) or tw.starts[j] > s + size + 4) and d[i - 1] == 0xFF \
                and b'\xff' * 4 not in tw.r.src[s - 4:s + size + 4]:
            return s
        i += size


def patch(r, tw, enc, alloc_raw):
    d = r.d
    tiles = bytearray()
    table = bytearray()
    n = TILE0
    for src, boxes in PAGES.items():
        ent = []
        for row, col, ncols, text, ytop, sep, *pos in boxes:
            tiles += box_tiles(d, enc(text), ncols, ytop, sep, *pos)
            for k in range(ncols):
                ent.append(((row * 32 + col + k) * 2, n + k))
                ent.append((((row + 1) * 32 + col + k) * 2, n + ncols + k))
            n += 2 * ncols
        ent += [((row * 32 + col) * 2, t) for row, col, t in EXTRA.get(src, [])]
        table += struct.pack('<II', 0x08000000 + src, len(ent))
        for off, t in ent:
            table += struct.pack('<HH', off, t)
    table += struct.pack('<I', 0)
    assert n <= 0x200
    t_tiles = alloc_raw(tw, compress(tiles))
    t_table = alloc_raw(tw, bytes(table))
    wrapper = r.add_code('''
        push {r4, r5, r6, r7, lr}
        movs r4, r0
        movs r5, r1
        ldr r2, =0x%X
        bl 9f
        ldr r6, =0x%X
    1:
        ldr r0, [r6]
        cmp r0, #0
        beq 5f
        ldr r1, [r6, #4]
        adds r6, #8
        cmp r0, r4
        bne 4f
    2:
        cmp r1, #0
        beq 3f
        ldrh r2, [r6]
        ldrh r3, [r6, #2]
        ldrh r7, [r5, r2]
        lsrs r7, r7, #12
        lsls r7, r7, #12
        orrs r7, r3
        strh r7, [r5, r2]
        adds r6, #4
        subs r1, #1
        b 2b
    3:
        ldr r0, =0x%X
        ldr r1, =0x%X
        swi 0x12
        b 1b
    4:
        lsls r1, r1, #2
        adds r6, r6, r1
        b 1b
    5:
        pop {r4, r5, r6, r7}
        pop {r0}
        bx r0
    9:
        bx r2
        .ltorg
    ''' % (DECOMP, 0x08000000 + t_table, 0x08000000 + t_tiles, VRAM))
    # bl の届く所（±4MB）に飛び先を置く
    tr = find_free(tw, CALL - 0x3F0000 if CALL > 0x3F0000 else 0x340000, CALL + 0x3F0000, 8)
    assert tr is not None, '飛び先を置く所がない'
    r.put(tr, assemble('ldr r2, [pc, #0]\nbx r2\n.word 0x%X' % (0x08000001 + wrapper), tr))
    # 配置図を展開する呼び出し（bl 0x81221D4）を、届くものは全部飛び先へ（ページの切りかえなどで何か所もある）
    calls = 0
    for j in range(max(0, tr - 0x3FF000), min(0x340000, tr + 0x3FF000), 2):
        if d[j + 1] & 0xF8 == 0xF0 and d[j + 3] & 0xF8 == 0xF8:
            try:
                if bytes(d[j:j + 4]) == bl(j, DECOMP_OFF):
                    r.put(j, bl(j, tr))
                    calls += 1
            except AssertionError:
                pass
    return n - TILE0, tr, calls
