"""絵として描かれた英語の見出しを日本語にする（たたかい・パソコンのボックス・おかねのまど）。
（場所は Journey v1.0.4。絵の中身は v1.0.1 と同じ）

・たたかいの「R B-INFO」（コマンドをえらぶときの左下。R でたたかいの ようす の画面）→「ようす」
    スプライトの絵 0x568014（tANS、展開して 0x200 = 32x32 1 枚。指している所は表 0x567C6C）
・たたかいの「L M-INFO」（わざをえらぶときの左下。L で わざの ぶんるい・いりょく・めいちゅう・せつめい）→「わざ」
    スプライトの絵 0x568184（tANS、0x200。表 0x567C64）
  どちらも字は 2〜25 列・15〜19 行目（地 9 の帯は 14〜20 行目）に白（1）で描いてある。
  日本語の字（4〜10 行目に絵、濁点は 2・3 行目）は 7 行あるので、下の点の模様（21・22 行目）も帯にして
  15〜21 行目（濁点があるときは 16〜22 行目）に白で描く（かげはなし）。横は 24 ドットなので 3 字まで。
  （「せつめい」は 4 字で入らないので「わざ」にした）
・おかねのまど（じどうはんばいき など、フィールドの左上）の「MONEY」→「おかね」
    スプライトの絵 0x7FED50（tANS、0x100 = 32x16。指している所 0x96F684）
    字は黄色の上から下へ E→C→D の色、まわりを 6 でふちどり。同じ描き方で描く。
    （ショップの MONEY は build.py の patch_shop_money が別に直している）
・パソコンのボックスの右上「START INFO」（START でポケモンの つよさ の小さいまど）→ START「みる」
    （「つよさ」の 3 字は 右はしの「さ」が 画面の はし（239 ドット目）で 切れるので 2 字に）
    BG1：字の絵 0xFAF864（tANS、0xC00 = 96 枚）・配置図 0xFAF6FC（tANS、0x800 = BG1 の 32x32）の
    0 行目 23〜29 列。START の札（6〜8 番）は残し、INFO（9・10 番）と右はしの 5 番（23 列目と同じ字の絵）に描く。
    右はしの 5 番は 23 列目と中身がちがってしまうので、あいている 95 番（何もない絵）を使う。
・その小さいまど（BG0：字の絵 0xFAF57C（tANS、0x600 = 48 枚）・配置図 0xFAF420（tANS、0x1000 = 32x64））の
    見出し Atk・Def・Spe・Ability・Item → こう・ぼう・すば・とくせい・どうぐ
    （HP・SpA・SpD は、たたかいの ようす の画面の日本語版と同じく そのまま）
    まどは配置図に 2 つ（27〜38 行・0〜12 列と 47〜58 行・17〜29 列）あるので両方かえる。
    SpA と Spe は左の字の絵（0x10 番）を、濁点の行（札の 2・3 行目）は ほかの札と字の絵（0x0B 番）を
    分けあっているので、かわった所には あいている 44〜47 番（何もない絵）を使う。

build.py から（dex_gfx.patch などの後に）:
    import more_gfx
    print('たたかい・ボックス・おかねのまど の絵の英語 （指している所 %d）' % more_gfx.patch(r, enc, alloc_raw, tw))
"""
import struct
import gfx_cache
import sprite_text as S
from lz77 import compress
from dex_tabs import tile_px, to_bytes, orient, repoint
from summary_labels import glyph

B_INFO, M_INFO, INFO_SIZE = 0x568014, 0x568184, 0x200
MONEY, MONEY_SIZE = 0x7FED50, 0x100
BOX_TILES, BOX_MAP = 0xFAF864, 0xFAF6FC
POP_TILES, POP_MAP = 0xFAF57C, 0xFAF420
# 英語版の 圧縮した絵の頭（確かめ用。v1.0.1 と同じ中身）
EXPECT_HEAD = {B_INFO: '05088c01', M_INFO: '05087c01', MONEY: '0504c800', BOX_TILES: '06306c04',
               BOX_MAP: '08809c01', POP_TILES: '05180803', POP_MAP: '08004901'}


def _size(d, src, tilemap=False):
    h = struct.unpack_from('<I', d, src)[0]
    if h & 0xF == 0:                    # LZ77
        return h >> 8
    return ((h >> 4) & 0x3FFF) * (1 if tilemap else 4)


def _relabel(r, alloc_raw, tw, tsrc, spec, spare):
    """bg_relabel.relabel と同じ。ただし足す字の絵は後ろに足さず、spare（あいている絵の番号）に入れる
    （後ろの VRAM には別の絵が入るので、足すと重なる）"""
    d = r.d
    ts = bytearray(gfx_cache.get(tsrc, _size(d, tsrc)))
    for t in spare:
        assert not any(ts[t * 32:t * 32 + 32]), 'あいていない絵 %X' % t
    maps = {m: bytearray(gfx_cache.get(m, _size(d, m, True))) for m in spec}
    want, touched = {}, set()
    for m, regions in spec.items():
        for c0, r0, cols, rows, fn in regions:
            px = [[0] * (cols * 8) for _ in range(rows * 8)]
            for rr in range(rows):
                for cc in range(cols):
                    e = struct.unpack_from('<H', maps[m], 2 * ((r0 + rr) * 32 + c0 + cc))[0]
                    P = orient(tile_px(ts, e & 0x3FF), e)
                    for y in range(8):
                        px[rr * 8 + y][cc * 8:cc * 8 + 8] = P[y]
            fn(px)
            for rr in range(rows):
                for cc in range(cols):
                    pos = (r0 + rr) * 32 + c0 + cc
                    e = struct.unpack_from('<H', maps[m], 2 * pos)[0]
                    P = [row[cc * 8:cc * 8 + 8] for row in px[rr * 8:rr * 8 + 8]]
                    want.setdefault(e & 0x3FF, []).append((m, pos, orient(P, e), e))
                    touched.add((m, pos))
    used_else = set()
    for m in maps:
        for i in range(len(maps[m]) // 2):
            if (m, i) not in touched:
                used_else.add(struct.unpack_from('<H', maps[m], 2 * i)[0] & 0x3FF)
    newtiles = {}
    spare = list(spare)
    for t, lst in want.items():
        orig = bytes(ts[t * 32:t * 32 + 32])
        b0 = to_bytes(lst[0][2])
        if all(to_bytes(x[2]) == b0 for x in lst) and (t not in used_else or b0 == orig):
            ts[t * 32:t * 32 + 32] = b0
            continue
        for m, pos, P, e in lst:
            if to_bytes(P) == orig:
                continue
            bs = to_bytes(orient(P, e))         # 向きを元にもどした絵（配置図の反転はそのまま）
            if bs not in newtiles:
                if not spare:
                    raise SystemExit('あいている字の絵が足りない（%07X の %X 番）' % (tsrc, t))
                k = spare.pop(0)
                ts[k * 32:k * 32 + 32] = bs
                newtiles[bs] = k
            struct.pack_into('<H', maps[m], 2 * pos, (e & 0xFC00) | newtiles[bs])
    n = repoint(r, tsrc, alloc_raw(tw, compress(bytes(ts))))
    for m in maps:
        n += repoint(r, m, alloc_raw(tw, compress(bytes(maps[m]))))
    return n


def _draw(d, codes, px, x0, x1, ytop, fg, shadow, adv=None, y0=0, y1=None):
    """codes を x0..x1 の真ん中に描く（地はぬらない）"""
    y1 = len(px) - 1 if y1 is None else y1
    n = len(codes)
    w = x1 - x0 + 1
    if adv is None:
        adv = 8 if 8 * (n - 1) + 7 <= w else (7 if 7 * (n - 1) + 7 <= w else 6)
    left = x0 + (w - (adv * (n - 1) + 7)) // 2
    for i, c in enumerate(codes):
        g = glyph(d, c)
        for gy in range(16):
            y = gy + ytop
            if not (y0 <= y <= y1):
                continue
            for gx in range(8):
                x = left + adv * i + gx
                v = g[gy][gx]
                if not v or not (x0 <= x <= x1):
                    continue
                if v == 1:
                    px[y][x] = fg
                elif shadow is not None and px[y][x] != fg:
                    px[y][x] = shadow


def _fill(px, x0, x1, y0, y1, colors, bg):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if colors is None or px[y][x] in colors:
                px[y][x] = bg


def patch(r, enc, alloc_raw, tw, b_info='ようす', m_info='わざ', money='おかね', box_info='みる'):
    d = r.d
    n = 0
    bad = ['%07X' % a for a, h in EXPECT_HEAD.items()
           if bytes(r.src[a:a + 4]).hex() != h or struct.pack('<I', 0x08000000 + a) not in r.src]
    if bad:
        print('  more_gfx: 絵が英語版とちがうので書かない', bad)
        return 0

    # たたかいの B-INFO・M-INFO（32x32、使っているのは上の 24 行）
    def info(word):
        codes = list(enc(word))
        dakuten = any(any(glyph(d, c)[y]) for c in codes for y in (2, 3))
        def edit(buf):
            px = S.get(buf, 0, 4, 4)
            _fill(px, 2, 25, 14, 20, None, 9)               # 字の帯（地 9）。0・1 と 26・27 列目は ふちの模様
            _fill(px, 1, 26, 21, 22, None, 9)               # 下の点の模様（21・22 行目）も帯にする（23 行目は下のふち）
            # 字の絵の 4〜10 行目を 15〜21 行目に。濁点（2・3 行目）があるときは 1 行下げる（R・L の札にかからないように）
            _draw(d, codes, px, 2, 25, 12 if dakuten else 11, 1, None, y0=14, y1=22)
            S.put(buf, 0, 4, 4, px)
        return edit
    n += S.replace(r, alloc_raw, tw, B_INFO, INFO_SIZE, info(b_info))
    n += S.replace(r, alloc_raw, tw, M_INFO, INFO_SIZE, info(m_info))

    # おかねのまどの MONEY（32x16）
    def edit_money(buf):
        px = S.get(buf, 0, 4, 2)
        for row in px:
            row[:] = [0] * 32
        codes = list(enc(money))
        mask = [[0] * 32 for _ in range(16)]
        _draw(d, codes, mask, 0, 31, -1, 1, None)        # 字の絵は 3〜9 行目に
        grad = {3: 0xE, 4: 0xE, 5: 0xE, 6: 0xC, 7: 0xC, 8: 0xD, 9: 0xD}
        for y in range(16):
            for x in range(32):
                if mask[y][x]:
                    px[y][x] = grad.get(y, 0xD)
        for y in range(16):                               # ふちどり（まわり 8 方向）
            for x in range(32):
                if mask[y][x]:
                    continue
                if any(0 <= y + dy < 16 and 0 <= x + dx < 32 and mask[y + dy][x + dx]
                       for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                    px[y][x] = 6
        S.put(buf, 0, 4, 2, px)
    n += S.replace(r, alloc_raw, tw, MONEY, MONEY_SIZE, edit_money)

    # ボックスの START INFO（BG1 の 0 行目 23〜29 列。字は 4、地は 8）
    def start_info(px):
        # px の x は 23 列目から。START の札は 9〜28、INFO の字は 33〜47、29 列目（右はし）は 48〜55
        _fill(px, 29, 55, 0, 7, None, 8)                   # INFO を消す
        _draw(d, list(enc(box_info)), px, 31, 55, -3, 4, None)   # 字の絵は 1〜7 行目（START の字と同じ高さ）
    n += _relabel(r, alloc_raw, tw, BOX_TILES, {BOX_MAP: [(23, 0, 7, 1, start_info)]}, [95])

    # START の小さいまどの見出し（地 5、字 A、かげ 7）
    # px は まどの 17 列目（左のふち 0403 の右）から。見出しの札：左の列 0〜23、右の列 52〜75。
    # 英語の字は札の 4〜11 行目。日本語は 2〜11 行目（濁点が 2・3 行目）に入れる
    cells = [(52, 75, 4, 18, 'こう'), (0, 23, 20, 34, 'ぼう'), (52, 75, 36, 50, 'すば'),
             (0, 27, 56, 70, 'とくせい'), (0, 23, 72, 86, 'どうぐ')]

    def popup(px):
        for x0, x1, y0, y1, word in cells:
            _fill(px, x0, x1, y0, y1, (0xA, 7), 5)
            _draw(d, list(enc(word)), px, x0, x1, y0, 0xA, 7)   # 字の絵は y0+4〜y0+11（英語と同じ行）
    n += _relabel(r, alloc_raw, tw, POP_TILES,
                  {POP_MAP: [(0, 27, 13, 12, popup), (17, 47, 13, 12, popup)]}, [44, 45, 46, 47])
    return n
