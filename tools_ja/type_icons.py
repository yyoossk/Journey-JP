"""タイプの絵（32x16 を 26 こ：タイプ 21 こ＋コンテスト 5 こ）を日本語にする。
・ずかんなど（expansion の gMoveTypes_Gfx、0x80132C）：白い字（F）とかげ（E）
・能力の画面（Journey の 3 文字の絵、0xFA80E4。同じ中身の 0xFA0C94 もあり、両方とも新しい絵へ）：左に印、右に白い字（かげなし）。字は 3 字まで
（場所は v1.0.4）
元の絵はゲームの展開の関数で展開（gfx_cache）し、字を消して日本語を描き、LZ77 で入れなおす。"""
import struct
import gfx_cache
from lz77 import compress
from summary_labels import glyph

SIZE = 26 * 256
DEX = 0x80132C
SUMMARY = 0xFA80E4
SUMMARY_COPY = 0xFA0C94     # SUMMARY と同じ圧縮データ（v1.0.1 の 0x1076E60 にあたる）
COPY_LEN = 2340             # SUMMARY の圧縮データの長さ
DEX_NAMES = ['？？？', 'ノーマル', 'かくとう', 'ひこう', 'どく', 'じめん', 'いわ', 'むし', 'ゴースト', 'はがね',
             '？？？', 'ほのお', 'みず', 'くさ', 'でんき', 'エスパー', 'こおり', 'ドラゴン', 'あく', 'フェアリー', 'ステラ',
             'かっこよさ', 'うつくしさ', 'かわいさ', 'かしこさ', 'たくましさ']
SUM_NAMES = ['？？？', 'ノーマ', 'かくと', 'ひこう', 'どく', 'じめん', 'いわ', 'むし', 'ゴスト', 'はがね',
             '？？？', 'ほのお', 'みず', 'くさ', 'でんき', 'エスパ', 'こおり', 'ドラゴ', 'あく', 'フェア', 'ステラ'] + DEX_NAMES[21:]


def unpack(buf, k):
    px = [[0] * 32 for _ in range(16)]
    for t in range(8):
        tx, ty = t % 4, t // 4
        for y in range(8):
            for x in range(8):
                b = buf[k * 256 + t * 32 + y * 4 + x // 2]
                px[ty * 8 + y][tx * 8 + x] = (b >> 4) if x & 1 else b & 15
    return px


def pack(px):
    out = bytearray()
    for t in range(8):
        tx, ty = t % 4, t // 4
        for y in range(8):
            for x in range(0, 8, 2):
                out.append(px[ty * 8 + y][tx * 8 + x] | (px[ty * 8 + y][tx * 8 + x + 1] << 4))
    return bytes(out)


def redraw(d, px, codes, x0, x1, y0, y1, ytop, fill, shadow):
    """x0..x1・y0..y1 の白い字（とかげ）を地の色にして、codes を真ん中に描く"""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if px[y][x] == 0xF or (shadow and px[y][x] == 0xE):
                px[y][x] = fill
    w = x1 - x0 + 1
    adv = 8 if 8 * (len(codes) - 1) + 7 <= w else (7 if 7 * (len(codes) - 1) + 7 <= w else 6)
    left = x0 + (w - (adv * (len(codes) - 1) + 7)) // 2
    for i, c in enumerate(codes):
        g = glyph(d, c)
        for gy in range(16):
            y = gy + ytop
            if not (y0 <= y <= y1 + 1) or y >= 16:
                continue
            for gx in range(8):
                v = g[gy][gx]
                x = left + adv * i + gx
                if not v or not (x0 <= x <= x1) or px[y][x] == 0:
                    continue
                if v == 1:
                    px[y][x] = 0xF
                elif shadow and px[y][x] != 0xF:
                    px[y][x] = 0xE


def patch(r, enc, alloc_raw, tw):
    d = r.d
    n = 0
    for src, names, summary in ((DEX, DEX_NAMES, False), (SUMMARY, SUM_NAMES, True)):
        buf = gfx_cache.get(src, SIZE)
        out = bytearray()
        for k in range(26):
            px = unpack(buf, k)
            codes = enc(names[k])
            if not summary:
                redraw(d, px, codes, 1, 30, 3, 12, 1, px[3][16], True)
            elif k < 21:
                redraw(d, px, codes, 13, 31, 3, 11, 0, px[3][20], False)
            else:
                redraw(d, px, codes, 1, 30, 3, 11, 0, px[3][16], False)
            out += pack(px)
        z = alloc_raw(tw, compress(bytes(out)))
        # この絵を指している所（CompressedSpriteSheet など）を全部新しい絵へ
        olds = [src]
        if summary:
            # 同じ圧縮データの写し（英語版で中身が同じときだけ）
            if bytes(r.src[SUMMARY_COPY:SUMMARY_COPY + COPY_LEN]) == bytes(r.src[src:src + COPY_LEN]):
                olds.append(SUMMARY_COPY)
        for o in olds:
            old = struct.pack('<I', 0x08000000 + o)
            i = d.find(old)
            while i >= 0:
                if i % 4 == 0 and bytes(r.src[i:i + 4]) == old:
                    r.put(i, struct.pack('<I', 0x08000000 + z), old)
                    n += 1
                i = d.find(old, i + 1)
    return n

