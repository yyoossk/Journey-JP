"""スプライト（OBJ）の絵の中の英語の字を消して、日本語フォントで描きなおす道具。
絵は 1 次元の並び（スプライト 1 つの字の絵が続けて並ぶ）として扱う。"""
import struct
import gfx_cache
from lz77 import compress
from summary_labels import glyph


def get(buf, start, w, h):
    px = [[0] * (w * 8) for _ in range(h * 8)]
    for ty in range(h):
        for tx in range(w):
            t = start + ty * w + tx
            for y in range(8):
                for x in range(8):
                    b = buf[t * 32 + y * 4 + x // 2]
                    px[ty * 8 + y][tx * 8 + x] = (b >> 4) if x & 1 else b & 15
    return px


def put(buf, start, w, h, px):
    for ty in range(h):
        for tx in range(w):
            t = start + ty * w + tx
            for y in range(8):
                for x in range(0, 8, 2):
                    buf[t * 32 + y * 4 + x // 2] = px[ty * 8 + y][tx * 8 + x] | (px[ty * 8 + y][tx * 8 + x + 1] << 4)


def text(px, d, codes, x0, x1, y0, y1, ytop, fg, shadow, bg=0, align='left', adv=None):
    """x0..x1・y0..y1 を bg でぬり、codes を描く（字の上の端 = ytop。日本語の字は 2〜11 行目に絵がある）"""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[y][x] = bg
    w = x1 - x0 + 1
    n = len(codes)
    if adv is None:
        adv = 8 if 8 * (n - 1) + 7 <= w else (7 if 7 * (n - 1) + 7 <= w else 6)
    tw = adv * (n - 1) + 7
    left = x0 if align == 'left' else (x0 + (w - tw) // 2 if align == 'center' else x1 - tw + 1)
    for i, c in enumerate(codes):
        g = glyph(d, c)
        for gy in range(16):
            y = gy + ytop
            if not (y0 <= y <= y1):
                continue
            for gx in range(8):
                v = g[gy][gx]
                x = left + adv * i + gx
                if not v or not (x0 <= x <= x1):
                    continue
                if v == 1:
                    px[y][x] = fg
                elif shadow is not None and px[y][x] != fg:
                    px[y][x] = shadow


def replace(r, alloc_raw, tw, src, size, edit):
    """src の圧縮した絵を展開し、edit(buf) で書きかえ、LZ77 で入れなおして指している所を全部かえる"""
    buf = bytearray(gfx_cache.get(src, size))
    edit(buf)
    z = alloc_raw(tw, compress(bytes(buf)))
    old = struct.pack('<I', 0x08000000 + src)
    n = 0
    i = r.d.find(old)
    while i >= 0:
        if i % 4 == 0:
            r.put(i, struct.pack('<I', 0x08000000 + z))
            n += 1
        i = r.d.find(old, i + 1)
    return n
