"""能力の画面（つよさをみる）の のこりの英語・見づらい所の直し（その 2）。

  build.py から  summary_fixes2.patch(r, enc, alloc_raw, tw)  で呼ぶ（かならず summary_fixes・form_fixes の あと。
  ROM を書き出す前）。
  1. メモのページの「Exp.」「Next Lv.」→「けいけんち」「つぎのレベル」
  2. コンテストのページの「Sheen」→「けづや」
  3. コンテストの部門の絵（かっこよさ など）を、小さい手がきの字（はば 5・高さ 7）で描きなおす
  4. 2 行に入らない コンテストわざの説明を tr/contest_desc2.tsv の文にする
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
アドレスは Journey v1.0.4（roms/journey_v104.gba）のもの（絵・配置図の中身は v1.0.1 と同じ）。
"""
import os
import struct
import gfx_cache
from lz77 import compress
from summary_labels import glyph
from summary_fixes import TYPE_ICON_COPIES, type_icon_slots, _lz77_dec, _slots, _current, _bg_size, _ink, _unpack, _pack, _tile_px, _tile_bytes, _orient

R = 0x08000000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------- 1・2. BG2 の見出し（Exp.・Next Lv.・Sheen）
#   能力の画面の BG2 は 字の絵 0xFB147C（0x180 こ、tANS）を 9 つの配置図が つかう（ページごとに 1 つ）。
#   見出しは BG の絵なので、字の絵の あいている所（何もない絵で、どの配置図も つかっていない 0x117〜）に
#   日本語の見出しの絵を足し、メモ（0xFB0978）・コンテスト（0xFB0A74）の配置図の その所だけを かえる。
#   （ほかの 7 つの配置図は summary_labels の表で あとから 番号を かえるので、ここでは さわらない）
BG_TILES = 0xFB147C
BG_MAPS = [0xFB1100, 0xFB0EF8, 0xFB0CD8, 0xFB0978, 0xFB01A4, 0xFB1228, 0xFB0BDC, 0xFB0270, 0xFB0A74]
BG, FG, SHADOW = 4, 6, 5
#   配置図 → (左の列, 上の行, 列の数, 行の数, 英語版の配置図の確かめ（行, 列, 番号）,
#            [(見出しの中の x0, x1, y0, y1（region の中の ドット）, 日本語)])
#   メモ：Exp. は 13 行目の 3 ドット目〜15 行目の 2 ドット目（16 ドット）、15 行目 3 ドット目が 区切り線、
#         Next Lv. は 15 行目 4 ドット目〜17 行目 3 ドット目。はばは 0〜5 列（48 ドット）。
#         「つぎの レベルまで」は 54 ドットで入らないので「つぎのレベル」
#   コンテスト：Sheen は 16 行目の 3 ドット目〜18 行目の 4 ドット目、0〜4 列（40 ドット）
BG_LABELS = {
    0xFB0978: (0, 13, 6, 5, [(13, 2, 0xCD), (14, 2, 0xCF), (16, 1, 0xD4), (16, 5, 0xD8)],
                [(0, 47, 3, 18, 'けいけんち'), (0, 47, 20, 35, 'つぎのレベル')]),
    0xFB0A74: (0, 16, 5, 3, [(17, 1, 0xC5), (17, 4, 0xC8)],
                [(0, 39, 3, 20, 'けづや')]),
}


def _draw_box(d, codes, px, x0, x1, y0, y1):
    """見出しの中（x0..x1, y0..y1）の字を消して、codes を 真ん中に描く（字 6・かげ 5、地 4）"""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[y][x] = BG
    gl = [glyph(d, c) for c in codes]
    ink = [_ink(g) for g in gl]
    rows = [y for g in gl for y in range(16) if any(g[y])]
    top, bot = min(rows), max(rows)
    ytop = y0 + (y1 - y0 + 1 - (bot - top + 1)) // 2 - top
    w = x1 - x0 + 1
    for gap in (2, 1, 0):
        tot = sum(b - a + 1 for a, b in ink) + gap * (len(ink) - 1)
        if tot + 1 <= w:
            break
    x = x0 + (w - tot - 1) // 2
    for g, (a, b) in zip(gl, ink):
        for gy in range(16):
            y = gy + ytop
            if not (y0 <= y <= y1):
                continue
            for gx in range(8):
                v = g[gy][gx]
                xx = x + gx - a
                if not v or not (x0 <= xx <= x1):
                    continue
                if v == 1:
                    px[y][xx] = FG
                elif px[y][xx] != FG:
                    px[y][xx] = SHADOW
        x += b - a + 1 + gap


def patch_bg_labels(r, enc, alloc_raw, tw, skipped):
    tsl = _slots(r.src, BG_TILES)
    if len(tsl) != 1 or _bg_size(r.src, BG_TILES) != 0x3000:
        skipped.append('%07X tiles' % BG_TILES)
        return 0
    cur = struct.unpack_from('<I', r.d, tsl[0])[0] - R
    ts = bytearray(gfx_cache.get(BG_TILES, 0x3000) if cur == BG_TILES else (_lz77_dec(r.d, cur) or b'')[:0x3000])
    if len(ts) != 0x3000:
        skipped.append('%07X tiles: 読めない' % BG_TILES)
        return 0
    nt = len(ts) // 32
    tile = lambda t: bytes(ts[t * 32:t * 32 + 32])
    # どの配置図も つかっていない 何もない字の絵（英語版・今の 両方で）
    used = set()
    maps = {}
    for m in BG_MAPS:
        sl, mp = _current(r, m, 0x800)
        maps[m] = (sl, mp)
        for buf in (gfx_cache.get(m, 0x800), mp):
            used |= {e & 0x3FF for e in struct.unpack('<1024H', bytes(buf[:0x800]))}
    free = [t for t in range(1, nt) if t not in used and not any(tile(t))]
    n = 0
    for m, (c0, r0, cols, rows, check, boxes) in BG_LABELS.items():
        sl, mp = maps[m]
        en = gfx_cache.get(m, 0x800)
        if not sl or any(struct.unpack_from('<H', en, 2 * (rr * 32 + cc))[0] & 0x3FF != t for rr, cc, t in check) \
                or bytes(mp) != bytes(en):
            skipped.append('%07X map' % m)
            continue
        px = [[0] * (cols * 8) for _ in range(rows * 8)]
        for rr in range(rows):
            for cc in range(cols):
                e = struct.unpack_from('<H', mp, 2 * ((r0 + rr) * 32 + c0 + cc))[0]
                P = _orient(_tile_px(ts, e & 0x3FF), e)
                for y in range(8):
                    px[rr * 8 + y][cc * 8:cc * 8 + 8] = P[y]
        for x0, x1, y0, y1, word in boxes:
            _draw_box(r.d, enc(word), px, x0, x1, y0, y1)
        for rr in range(rows):
            for cc in range(cols):
                pos = (r0 + rr) * 32 + c0 + cc
                e = struct.unpack_from('<H', mp, 2 * pos)[0]
                bs = _tile_bytes([row[cc * 8:cc * 8 + 8] for row in px[rr * 8:rr * 8 + 8]])
                if bs == _tile_bytes(_orient(_tile_px(ts, e & 0x3FF), e)):
                    continue                       # かわらない
                k = next((t for t in range(nt) if tile(t) == bs), None)
                if k is None:
                    if not free:
                        skipped.append('%07X: あいている字の絵が足りない' % m)
                        return n
                    k = free.pop(0)
                    ts[k * 32:k * 32 + 32] = bs
                struct.pack_into('<H', mp, 2 * pos, (e & 0xF000) | k)    # 向きは 元にもどした絵なので 反転なし
        z = alloc_raw(tw, compress(bytes(mp)))
        for s in sl:
            r.put(s, struct.pack('<I', R + z))
        n += 1
    z = alloc_raw(tw, compress(bytes(ts)))
    r.put(tsl[0], struct.pack('<I', R + z))
    return n


# ---------------------------------------------------------------- 3. コンテストの部門の絵
#   能力の画面のタイプの絵（0xFA80E4。v1.0.4 では 同じ絵が 0xFA0C94 にもあり、両方を直す。32x16 を 26 こ）の 21〜25 番。わざの一覧と、コンテストのページの
#   五角形のまわりで つかう。字の所は 高さ 7（4〜10 行目）・はば 28（2〜29 列）しかなく、16 ドットの字を
#   つめて描くと読めないので、はば 5 まで・高さ 7 の 小さい かなを 手で描いた。
#   summary_fixes が置いた 今の絵（LZ77）を展開し、英語版の絵から 字を消して 描きなおす
TYPE_SUMMARY = 0xFA80E4
TYPE_SIZE = 26 * 256
CONTEST_NAMES = ['かっこよさ', 'うつくしさ', 'かわいさ', 'かしこさ', 'たくましさ']
KANA = {
    'か': ['.#...', '.#..#', '####.', '.#.#.', '#..#.', '#..#.', '#.##.'],
    'っ': ['....', '....', '....', '###.', '...#', '..#.', '##..'],
    'こ': ['.....', '####.', '...#.', '.....', '.....', '#....', '.####'],
    'よ': ['..#..', '..###', '..#..', '..#..', '.###.', '#.#.#', '.#...'],
    'さ': ['.#...', '#####', '..#..', '...#.', '.##..', '#....', '.###.'],
    'う': ['.##.', '....', '###.', '...#', '...#', '..#.', '##..'],
    'つ': ['.....', '####.', '....#', '....#', '...#.', '.##..', '.....'],
    'く': ['...#', '..#.', '.#..', '#...', '.#..', '..#.', '...#'],
    'し': ['#...', '#...', '#...', '#...', '#...', '#..#', '.##.'],
    'わ': ['.#...', '###..', '.#.##', '.##.#', '##..#', '.#..#', '.#.#.'],
    'い': ['#....', '#....', '#...#', '#...#', '#...#', '#.#..', '.#...'],
    'た': ['.#...', '###..', '.#...', '.#.##', '#....', '#..#.', '#..##'],
    'ま': ['..#..', '#####', '..#..', '#####', '..#..', '.###.', '#.##.'],
}
C_Y0, C_X0, C_X1 = 4, 2, 29        # 字の上の行・字を置ける 左右のはし


def patch_contest_icons(r, skipped):
    sl = type_icon_slots(r.src)
    if not sl:
        skipped.append('contest icons: slot')
        return 0
    slots = [s for s, a in sl]
    cur = struct.unpack_from('<I', r.d, slots[0])[0] - R
    now = _lz77_dec(r.d, cur) if cur not in TYPE_ICON_COPIES else None
    if any(struct.unpack_from('<I', r.d, s)[0] != R + cur for s in slots):
        skipped.append('contest icons: 指している絵が そろっていない')
        return 0
    if now is None or len(now) < TYPE_SIZE:
        skipped.append('contest icons: summary_fixes の絵が ない')
        return 0
    en = gfx_cache.get(TYPE_SUMMARY, TYPE_SIZE)
    out = bytearray(now[:TYPE_SIZE])
    for i, word in enumerate(CONTEST_NAMES):
        k = 21 + i
        px = _unpack(en, k)
        # 英語の字（F）を その行の 地の色にする
        for y in range(3, 12):
            row = [v for v in px[y][1:31] if v not in (0, 0xF)]
            fill = max(set(row), key=row.count)
            for x in range(1, 31):
                if px[y][x] == 0xF:
                    px[y][x] = fill
        tot = sum(len(KANA[c][0]) for c in word) + len(word) - 1
        assert tot <= C_X1 - C_X0 + 1, word
        x = C_X0 + (C_X1 - C_X0 + 1 - tot) // 2
        for c in word:
            for y, line in enumerate(KANA[c]):
                for dx, ch in enumerate(line):
                    if ch == '#':
                        px[C_Y0 + y][x + dx] = 0xF
            x += len(KANA[c][0]) + 1
        out[k * 256:(k + 1) * 256] = _pack(px)
    return out, slots


# ---------------------------------------------------------------- 4. コンテストわざの説明
#   gContestEffects（0x08573F20、1 件 12 バイト：部門・アピール・ぼうがい・0、+4 説明、+8 関数）。
#   能力の画面（0x26F03A〜）は 説明を 最大幅 136（0x88）に 自動で折り返して 2 行の窓に出すので、
#   3 行になる文は 3 行目が切れる。tr/contest_desc2.tsv の 2 行に入る文を 新しく置き、ポインタだけ かえる
CONTEST_EFFECTS = 0x573F20
CONTEST_EFFECT_COUNT = 48


def patch_contest_desc(r, enc, tw, skipped):
    path = os.path.join(ROOT, 'tr', 'contest_desc2.tsv')
    n = 0
    for line in open(path, encoding='utf-8'):
        if not line.strip() or line.startswith('#'):
            continue
        k, en, jp = line.rstrip('\n').split('\t')[:3]
        k = int(k)
        slot = CONTEST_EFFECTS + 12 * k + 4
        p = struct.unpack_from('<I', r.src, slot)[0] - R
        e = enc(en)
        if not (0 <= k < CONTEST_EFFECT_COUNT) or bytes(r.src[p:p + len(e) + 1]) != e + b'\xff':
            skipped.append('contest desc %d' % k)
            continue
        r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
        n += 1
    return n


def patch(r, enc, alloc_raw, tw):
    n = 0
    skipped = []
    n += patch_bg_labels(r, enc, alloc_raw, tw, skipped)
    res = patch_contest_icons(r, skipped)
    if res:
        out, slots = res
        z = alloc_raw(tw, compress(bytes(out)))
        for s in slots:
            r.put(s, struct.pack('<I', R + z))
        n += len(slots)
    n += patch_contest_desc(r, enc, tw, skipped)
    if skipped:
        print('summary_fixes2: 英語版とちがうので書かなかった:', skipped)
    return n
