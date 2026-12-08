"""ずかんのくわしい画面の上の見出し（INFO AREA STATS EVO CRY SIZE）を日本語にする。
見出しは BG の絵（字の絵＋配置図、どちらも tANS）。ページごとに配置図がちがい、今のページの見出しだけ白い字。
・ページごとに上の 2 行（30 列）の絵を作りなおす（字を消し、6 つの見出しを等しい幅に並べて描く）
・字の絵の番号ごとに、作りなおした絵が全部のページで同じなら、その字の絵を書きかえる
・ちがうとき・ほかの所でも使っているときは、新しい字の絵を後ろに足し、配置図をそれに向ける"""
import struct
import gfx_cache
from lz77 import compress
from summary_labels import glyph

LABELS = ['せつめい', 'ぶんぷ', 'のうりょく', 'しんか', 'なきごえ', 'おおきさ']
# 字の絵 → [(配置図, 今のページ)]
PAGES = {
    0x11FBAB0: [(0x11FA944, 0), (0xFED534, 1), (0x11FA740, 2)],
    0x11FB784: [(0x11FA69C, 3)],
    0x11FB304: [(0x11FA4E8, 4), (0x11FA3C0, 5)],
}
X0, X1, Y0, Y1 = 18, 221, 1, 12        # 字を消す所
BG = 7
STYLE = {False: (6, 9), True: (1, 0xF)}   # (字, ふち)


def size_of(d, src, tilemap=False):
    h = struct.unpack_from('<I', d, src)[0]
    return ((h >> 4) & 0x3FFF) * (1 if tilemap else 4)     # 配置図はバイト数


def tile_px(ts, t):
    return [[(ts[t * 32 + y * 4 + x // 2] >> (4 * (x & 1))) & 15 for x in range(8)] for y in range(8)]


def to_bytes(P):
    out = bytearray()
    for y in range(8):
        for x in range(0, 8, 2):
            out.append(P[y][x] | (P[y][x + 1] << 4))
    return bytes(out)


def orient(P, e):
    if e & 0x400:
        P = [r[::-1] for r in P]
    if e & 0x800:
        P = P[::-1]
    return P


def draw_row(d, enc, ts, tm, cur):
    px = [[0] * 240 for _ in range(16)]
    for r in range(2):
        for c in range(30):
            e = struct.unpack_from('<H', tm, 2 * (r * 32 + c))[0]
            P = orient(tile_px(ts, e & 0x3FF), e)
            for y in range(8):
                for x in range(8):
                    px[r * 8 + y][c * 8 + x] = P[y][x]
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            px[y][x] = BG
    slot = (X1 - X0 + 1) / len(LABELS)
    for i, word in enumerate(LABELS):
        codes = enc(word)
        fg, ol = STYLE[i == cur]
        adv = 7 if len(codes) <= 4 else 6
        w = adv * (len(codes) - 1) + 7
        left = int(X0 + slot * i + (slot - w) / 2)
        mask = set()
        for k, ch in enumerate(codes):
            g = glyph(d, ch)
            for gy in range(16):
                for gx in range(8):
                    if g[gy][gx] == 1:
                        mask.add((gy + 1, left + adv * k + gx))
        for (y, x) in mask:
            px[y][x] = fg
        for (y, x) in mask:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if (yy, xx) not in mask and Y0 - 1 <= yy <= Y1 + 1 and X0 - 1 <= xx <= X1 + 1:
                        px[yy][xx] = ol
    return px


def patch(r, enc, alloc_raw, tw):
    d = r.d
    nrep = 0
    added = 0
    for tsrc, pages in PAGES.items():
        ts = bytearray(gfx_cache.get(tsrc, size_of(d, tsrc)))
        ntiles = len(ts) // 32
        maps = {m: bytearray(gfx_cache.get(m, size_of(d, m, True))) for m, _ in pages}
        want = {}          # 字の絵の番号 → [(配置図, 場所, 絵)]
        for m, cur in pages:
            px = draw_row(d, enc, ts, maps[m], cur)
            for rr in range(2):
                for c in range(2, 28):
                    e = struct.unpack_from('<H', maps[m], 2 * (rr * 32 + c))[0]
                    P = [row[c * 8:c * 8 + 8] for row in px[rr * 8:rr * 8 + 8]]
                    want.setdefault(e & 0x3FF, []).append((m, rr * 32 + c, orient(P, e), e))
        # ほかの所での使われ方
        used_else = set()
        for m in maps:
            for i in range(len(maps[m]) // 2):
                if (i % 32) in range(2, 28) and i // 32 < 2:
                    continue
                used_else.add(struct.unpack_from('<H', maps[m], 2 * i)[0] & 0x3FF)
        newtiles = {}
        for t, lst in want.items():
            same = all(to_bytes(x[2]) == to_bytes(lst[0][2]) for x in lst)
            orig = bytes(ts[t * 32:t * 32 + 32])
            if same and (t not in used_else or to_bytes(lst[0][2]) == orig):
                ts[t * 32:t * 32 + 32] = to_bytes(lst[0][2])
                continue
            for m, pos, P, e in lst:
                # 向きはなし（P は画面の向きにもどして作る）
                Pscr = orient(P, e)
                b = to_bytes(Pscr)
                if b == orig and not (e & 0xC00):
                    continue
                if b not in newtiles:
                    newtiles[b] = ntiles + len(newtiles)
                struct.pack_into('<H', maps[m], 2 * pos, (e & 0xF000) | newtiles[b])
        for b in newtiles:
            ts += b
        added += len(newtiles)
        assert ntiles + len(newtiles) <= 0x200
        z = alloc_raw(tw, compress(bytes(ts)))
        nrep += repoint(r, tsrc, z)
        for m, _ in pages:
            zm = alloc_raw(tw, compress(bytes(maps[m])))
            nrep += repoint(r, m, zm)
    return nrep, added


def repoint(r, old, new):
    o = struct.pack('<I', 0x08000000 + old)
    n = 0
    i = r.d.find(o)
    while i >= 0:
        if i % 4 == 0:
            r.put(i, struct.pack('<I', 0x08000000 + new))
            n += 1
        i = r.d.find(o, i + 1)
    return n
