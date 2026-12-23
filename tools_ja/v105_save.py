"""v1.0.5 の機能を v1.0.4 の日本語版に足す（v105_save：セーブの形が変わるもの）

1. バッグ：どうぐ 180 → 220、わざマシン 196 → 226（v1.0.5 と同じ）
   Journey はポケットの 30 個目（どうぐ）・64 個目（わざマシン）より後ろを SaveBlock1 の別の所に置いている
   （BagPocket_GetSlotData 0x189B3C など）。
     どうぐ   : SB1+0x1A90 に「ITEX」、SB1+0x1A94 から（v1.0.4 は 150 こ → 0x1CEC まで、v1.0.5 は 190 こ → 0x1D8C まで）
     わざマシン: SB1+0x36A0 に「TMEX」、SB1+0x36A4 から（v1.0.4 は 132 こ → 0x38B4 まで、v1.0.5 は 162 こ → 0x392C まで）
   「ITEX」「TMEX」がないときは、そこを 0 でうめてから印を書く（CpuSet の数 0x12E/0x10A → 0x17E/0x146。v1.0.5 も同じ値）。
   SB1+0x1D10〜 は 新しいゲームのとき ClearSecretBases（0x822BC00、呼ぶのは新しいゲームの所 1 か所だけ）が FF を書くが、
   そのあと はじめてバッグを使うとき 0 でうめなおすので 新しいゲームでは問題ない。
   バッグの名前の入れ物（Alloc(197 × 35)、0x24A558）も 227 × 35 にする。
"""
import struct

BAG_ITEMS = 220
BAG_TMS = 226


def u32(r, o):
    return struct.unpack_from('<I', r.src, o)[0]


def patch_bag(r):
    n = 0
    # SetBagItemsPointers（0x18A054）
    r.put(0x18A062, bytes([BAG_ITEMS, 0x21]), b'\xb4\x21')          # movs r1, #180 → #220（どうぐの数）
    assert BAG_TMS <= 0x3FF
    r.put(0x18A0A8, struct.pack('<I', 0x0800 | BAG_TMS), struct.pack('<I', 0x08C4))   # 数 196 | (id 2 << 10)
    # そのあと 同じ値から きのみ の所（SB1+0x790）を出している：0x8C4 - 0x35 - 0xFF → 0x8E2 - 0x53 - 0xFF
    sub = (0x0800 | BAG_TMS) - 0x790 - 0xFF
    assert 0 < sub < 256
    r.put(0x18A08C, bytes([sub, 0x39]), b'\x35\x39')
    n += 3
    # うしろの所を 0 でうめる数（半語）
    fill_items = 0x01000000 | (2 * (BAG_ITEMS - 30) + 2)
    fill_tms = 0x01000000 | (2 * (BAG_TMS - 64) + 2)
    assert (fill_items, fill_tms) == (0x0100017E, 0x01000146)
    for o in (0x189C1C, 0x189D28, 0x18A050, 0x18A91C, 0x18AA48, 0x18AB70, 0x18AC6C):
        r.put(o, struct.pack('<I', fill_items), struct.pack('<I', 0x0100012E))
        n += 1
    for o in (0x189C28, 0x189D34, 0x18A044, 0x18A924, 0x18AA4C, 0x18AB74, 0x18AC70):
        r.put(o, struct.pack('<I', fill_tms), struct.pack('<I', 0x0100010A))
        n += 1
    # バッグの名前の入れ物：Alloc((最大 + 1) × 35)
    size = ((max(BAG_ITEMS, BAG_TMS) + 1) * 35 + 3) & ~3
    r.put(0x24A558, struct.pack('<I', size), struct.pack('<I', 0x1AF0))
    n += 1
    return n


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_bag(r)
    return n
