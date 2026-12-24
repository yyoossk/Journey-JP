"""版の表示（「V1.0.4」）を消す（build.py から patch(r, alloc_raw, tw) を呼ぶ）。Journey v1.0.4 用

タイトル画面の右下の「V1.0.4」は字ではなく スプライトの絵。タイトル画面の「PRESS START」「©2026 STREY」「V1.0.4」は
1 つの圧縮した絵（0x11BD8F8、32 字ぶん 0x400 バイト。CompressedSpriteSheet 0x119916C の {0x091BD8F8, 0x400, 0x1702}）で、
0〜11 字目が PRESS START、12〜23 字目が ©2026 STREY、24〜31 字目が V1.0.4（32×8 の スプライト 2 つ、x 201・233、y 152）。
24〜31 字目を すきとおる色（0）にした絵を LZ77 で置いて、表のポインタ（0x119916C）を付けかえる。
（殿堂入りの「ポケモン ジャーニー v1.0.5」は v105_ui.halloffame の文から版を消した。ほかに版を出す所はない：
 ROM の中の版の文は殿堂入りの 0x8BF5E8 だけで、それは v105_ui の殿堂入りで読まれなくなっている）"""
import struct
import zlib
import gfx_cache
from lz77 import compress

SHEET = 0x11BD8F8
SHEET_SIZE = 0x400
SHEET_PTR = 0x119916C           # CompressedSpriteSheet の data（後ろに 大きさ 0x400・タグ 0x1702）
VER_TILES = range(24, 32)         # 29〜31 字目は もとから からっぽ
SHEET_CRC = 0x11E79615           # 展開した絵の CRC32（英語版 v1.0.4 の中身であることの確かめ）


def patch(r, alloc_raw, tw):
    assert bytes(r.src[SHEET_PTR:SHEET_PTR + 8]) == struct.pack('<IHH', 0x08000000 + SHEET, SHEET_SIZE, 0x1702)
    ts = bytearray(gfx_cache.get(SHEET, SHEET_SIZE))
    assert zlib.crc32(ts) == SHEET_CRC, 'タイトル画面の 字の絵の 中身が ちがう'
    for t in VER_TILES:
        ts[t * 32:t * 32 + 32] = bytes(32)
    r.put(SHEET_PTR, struct.pack('<I', 0x08000000 + alloc_raw(tw, compress(bytes(ts)))),
          struct.pack('<I', 0x08000000 + SHEET))
    return 1
