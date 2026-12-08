"""BG の絵（字の絵＋配置図）の一部を描きなおす共通の道具（dex_tabs.py と同じ考え方）。
relabel(r, alloc_raw, tw, 字の絵, {配置図: [(左の列, 上の行, 列の数, 行の数, 描く関数)]})
描く関数は、その所の絵（行のリスト、1 ドット 1 色番号）を受けとって書きかえる。
書きかえた字の絵が、使われている所で全部同じなら字の絵そのものを書きかえ、ちがえば新しい字の絵を足す。"""
import struct
import gfx_cache
from lz77 import compress
from dex_tabs import tile_px, to_bytes, orient, repoint


def size_of(d, src, tilemap=False):
    h = struct.unpack_from('<I', d, src)[0]
    if h & 0xF == 0:                    # LZ77
        return h >> 8
    return ((h >> 4) & 0x3FFF) * (1 if tilemap else 4)


def relabel(r, alloc_raw, tw, tsrc, spec):
    d = r.d
    ts = bytearray(gfx_cache.get(tsrc, size_of(d, tsrc)))
    ntiles = len(ts) // 32
    maps = {m: bytearray(gfx_cache.get(m, size_of(d, m, True))) for m in spec}
    want = {}
    touched = set()
    for m, regions in spec.items():
        for c0, r0, cols, rows, fn in regions:
            px = [[0] * (cols * 8) for _ in range(rows * 8)]
            for rr in range(rows):
                for cc in range(cols):
                    e = struct.unpack_from('<H', maps[m], 2 * ((r0 + rr) * 32 + c0 + cc))[0]
                    P = orient(tile_px(ts, e & 0x3FF), e)
                    for y in range(8):
                        for x in range(8):
                            px[rr * 8 + y][cc * 8 + x] = P[y][x]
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
    for t, lst in want.items():
        orig = bytes(ts[t * 32:t * 32 + 32])
        b0 = to_bytes(lst[0][2])
        if all(to_bytes(x[2]) == b0 for x in lst) and (t not in used_else or b0 == orig):
            ts[t * 32:t * 32 + 32] = b0
            continue
        for m, pos, P, e in lst:
            b = to_bytes(P)
            if b == orig:
                continue
            bs = to_bytes(orient(P, e))
            if bs not in newtiles:
                newtiles[bs] = ntiles + len(newtiles)
            struct.pack_into('<H', maps[m], 2 * pos, (e & 0xF000) | newtiles[bs])
    for b in newtiles:
        ts += b
    n = repoint(r, tsrc, alloc_raw(tw, compress(bytes(ts))))
    for m in maps:
        n += repoint(r, m, alloc_raw(tw, compress(bytes(maps[m]))))
    return n, len(newtiles)
