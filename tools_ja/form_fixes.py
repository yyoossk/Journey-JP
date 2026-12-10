"""ずかんの「すがた」のページの下の帯と上の見出し・能力の画面の コンテストわざの「App.」「Jam」の直し。

  build.py から  form_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（かならず summary_labels・summary_fixes の あと。
  ROM を書き出す前）。
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
アドレスは Journey v1.0.4（roms/journey_v104.gba）のもの（文・絵の中身は v1.0.1 と同じ）。
"""
import struct
from lz77 import compress
from summary_fixes import _lz77_dec
import summary_labels

R = 0x08000000


# ---------------------------------------------------------------- 1. ずかんの「すがた」のページの下の帯
#   0x81E02F8（下の帯を描く関数）が 0x89BFF88 ＋ 0x20 / ＋ 0x38 を AddTextPrinterParameterized3 にわたす
#   （ポインタの表はない。0x89BFF88 を指すのは 0x1E0390・0x1E0560。+0x00 は「しんか」のページの帯で dex_fixes が直した）。
#   +0x20（0x9BFFA8）：すがたが ある ポケモン   「✚Forms ⒶCheck STARTEvos」
#   +0x38（0x9BFFC0）：すがたが ない ポケモン   「ⒶForm mode  STARTEvos」
#   「しんか」のページの「✚しんか Ⓐみる STARTすがた」に合わせる
FORMS_BAR = [
    (0x9BFFA8, '{F8 0C}Forms {F8 00}Check {F8 04}Evos', '{F8 0C}すがた {F8 00}みる {F8 04}しんか', 23),
    (0x9BFFC0, '{F8 00}Form mode  {F8 04}Evos', '{F8 00}すがた {F8 04}しんか', 20),
]


# ---------------------------------------------------------------- 2. コンテストわざの App. / Jam
#   能力の画面の コンテストわざの くわしい所（BG1、配置図 0xFB0270）の 15・18 行目の 0〜3 列。
#   summary_labels が 配置図の展開（bl 0x81221D4）に はさんだ プログラム（配置図ごとに 番号を書きかえる表と、
#   0x0600B000 へ展開する字の絵）に、この配置図の分を足す（表と字の絵を 新しく置きなおし、プログラムの
#   中の 2 つのポインタだけを かえる）
CONTEST_MAP = 0xFB0270
SUMMARY_CODE = (0x260000, 0x280000)  # 能力の画面のプログラム（CONTEST_MAP を指すのは 0x271774）
CONTEST_BOXES = [(15, 0, 4, 'アピール', 2, None, 2, 7), (18, 0, 4, 'ぼうがい', 0, None, 3, 7)]
CALL = summary_labels.CALL           # 0x2714E6（ここの bl の飛び先 → プログラム）
DECOMP = summary_labels.DECOMP       # 0x081221D5
VRAM = summary_labels.VRAM           # 0x0600B020
TILE0 = summary_labels.TILE0         # 0x181


def _bl_target(d, j):
    hi, lo = struct.unpack_from('<HH', d, j)
    if hi & 0xF800 != 0xF000 or lo & 0xF800 != 0xF800:
        return None
    off = ((hi & 0x7FF) << 11) | (lo & 0x7FF)
    if off & 0x200000:
        off -= 0x400000
    return j + 4 + off * 2


def _find_label_wrapper(r):
    """summary_labels の プログラムの ポインタの所（DECOMP・表・字の絵・VRAM の 4 つ）を さがす"""
    d = r.d
    tr = _bl_target(d, CALL)
    if tr is None or tr == summary_labels.DECOMP_OFF:
        return None
    if bytes(d[tr:tr + 4]) != bytes.fromhex('004a1047'):     # ldr r2,[pc,#0] ; bx r2
        return None
    w = (struct.unpack_from('<I', d, tr + 4)[0] - R) & ~1
    for i in range(w & ~3, w + 0x100, 4):
        v = struct.unpack_from('<4I', d, i)
        if v[0] == DECOMP and v[3] == VRAM:
            return i + 4               # 表のポインタの所（その次が 字の絵）
    return None


def patch_contest_labels(r, enc, alloc_raw, tw, skipped):
    d = r.d
    # 英語版で この配置図が 同じ所から 展開されているか（ポインタの所が英語版と同じ）
    if struct.pack('<I', R + CONTEST_MAP) not in r.src[SUMMARY_CODE[0]:SUMMARY_CODE[1]]:
        skipped.append('%07X contest map' % CONTEST_MAP)
        return 0
    lit = _find_label_wrapper(r)
    if lit is None:
        skipped.append('contest labels: summary_labels の プログラムが ない')
        return 0
    t_table = struct.unpack_from('<I', d, lit)[0] - R
    t_tiles = struct.unpack_from('<I', d, lit + 4)[0] - R
    tiles = _lz77_dec(d, t_tiles)
    if tiles is None or len(tiles) % 64:
        skipped.append('contest labels: 字の絵が 読めない')
        return 0
    # 今の表を読む（src, 数, (場所, 字の番号) × 数 … 0 で終わり）
    table = bytearray()
    i = t_table
    while True:
        src = struct.unpack_from('<I', d, i)[0]
        if src == 0:
            break
        cnt = struct.unpack_from('<I', d, i + 4)[0]
        if src == R + CONTEST_MAP:
            skipped.append('contest labels: もう 入っている')
            return 0
        table += d[i:i + 8 + 4 * cnt]
        i += 8 + 4 * cnt
    n = TILE0 + len(tiles) // 32
    tiles = bytearray(tiles)
    ent = []
    for row, col, ncols, text, ytop, sep, *pos in CONTEST_BOXES:
        tiles += summary_labels.box_tiles(d, enc(text), ncols, ytop, sep, *pos)
        for k in range(ncols):
            ent.append(((row * 32 + col + k) * 2, n + k))
            ent.append((((row + 1) * 32 + col + k) * 2, n + ncols + k))
        n += 2 * ncols
    if n > 0x200:
        skipped.append('contest labels: 字の絵が 多すぎる')
        return 0
    table += struct.pack('<II', R + CONTEST_MAP, len(ent))
    for off, t in ent:
        table += struct.pack('<HH', off, t)
    table += struct.pack('<I', 0)
    z_tiles = alloc_raw(tw, compress(bytes(tiles)))
    z_table = alloc_raw(tw, bytes(table))
    r.put(lit, struct.pack('<II', R + z_table, R + z_tiles))
    return len(ent)


# ---------------------------------------------------------------- 3. 「すがた」のページの上の見出し
#   「すがた」のページは 自分の配置図（0x9C1A38。字の絵は「しんか」のページと同じ 0x9C2BDC）を読むので、
#   dex_tabs が「しんか」のページ（0x9C1AF4）に した 見出しの直しが なく、「しんか」の所が「| か」になっていた。
#   英語版で 2 つの配置図の 上の 2 行が同じなのを確かめ、今の「しんか」の配置図の 上の 2 行を写す
FORMS_MAP, EVO_MAP = 0x9C1A38, 0x9C1AF4


def _map_slots(src, addr):
    out = []
    p = struct.pack('<I', R + addr)
    i = src.find(p)
    while i >= 0:
        if i % 4 == 0:
            out.append(i)
        i = src.find(p, i + 1)
    return out


def patch_forms_tabs(r, alloc_raw, tw, skipped):
    import gfx_cache
    import dex_tabs
    fs, es = _map_slots(r.src, FORMS_MAP), _map_slots(r.src, EVO_MAP)
    if not fs or not es:
        skipped.append('forms tabs: slot')
        return 0
    size = dex_tabs.size_of(r.src, FORMS_MAP, True)
    if size != dex_tabs.size_of(r.src, EVO_MAP, True):
        skipped.append('forms tabs: size')
        return 0
    en_forms = bytearray(gfx_cache.get(FORMS_MAP, size))
    en_evo = gfx_cache.get(EVO_MAP, size)
    if en_forms[:128] != en_evo[:128]:
        skipped.append('forms tabs: 英語版で上の 2 行がちがう')
        return 0
    cur = struct.unpack_from('<I', r.d, es[0])[0] - R
    if cur == EVO_MAP:
        skipped.append('forms tabs: dex_tabs の直しが ない')
        return 0
    jp_evo = _lz77_dec(r.d, cur)
    if jp_evo is None or len(jp_evo) < 128:
        skipped.append('forms tabs: しんかの配置図が 読めない')
        return 0
    if struct.unpack_from('<I', r.d, fs[0])[0] != R + FORMS_MAP:
        skipped.append('forms tabs: もう 直っている')
        return 0
    en_forms[:128] = jp_evo[:128]
    z = alloc_raw(tw, compress(bytes(en_forms)))
    for s in fs:
        r.put(s, struct.pack('<I', R + z))
    return len(fs)


def patch(r, enc, alloc_raw, tw):
    src = r.src
    n = 0
    skipped = []

    n += patch_forms_tabs(r, alloc_raw, tw, skipped)

    for off, en, jp, room in FORMS_BAR:
        e, j = enc(en), enc(jp)
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or bytes(r.d[off:off + len(e) + 1]) != e + b'\xff' \
                or len(e) + 1 != room or len(j) + 1 > room:
            skipped.append('%07X %s' % (off, en))
            continue
        r.put(off, j + b'\xff' * (room - len(j)))
        n += 1

    n += patch_contest_labels(r, enc, alloc_raw, tw, skipped)

    if skipped:
        print('form_fixes: 英語版とちがうので書かなかった:', skipped)
    return n
