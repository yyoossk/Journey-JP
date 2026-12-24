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
import os, struct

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
    n += patch_tms(r, enc, alloc_raw, tw)
    if not os.environ.get("JP_NO_BOX21"):      # 試し用：21 箱を入れない ROM（くらべるため）
        n += patch_boxes(r, enc, alloc_raw, tw)
    return n


# ---------------------------------------------------------------- わざマシン 197〜226
R = 0x08000000
V105 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'roms', 'journey_v105.gba')
ITEMS = 0x8C8524            # gItemsInfo（0x30 バイト × 984。名前 +0x14、説明 +0xC、複数形 +0x18）
ITEMS_V105 = 0xAB2A9C       # v1.0.5 の gItemsInfo（× 1014）
N_ITEMS = 984
N_ITEMS_NEW = 1014          # わざマシン197〜226 ＝ 道具の番号 984〜1013（v1.0.5 と同じ番号）
N_ITEMS_TABLE = 1016        # 表の数。「番号 < 数」の確かめが movs #imm; lsls #2 なので 4 の倍数にする（1014・1015 は 0 番の写し）
TMHM = 0x8C8210             # gTMHMItemMoveIds（{道具, わざ} × 197。0 番は空）
TMHM_V105 = 0xACDA80
N_TM_OLD, N_TM_NEW = 196, 226
TM01 = 582                  # 道具 → わざマシンの番号・わざ の表（switch の表）は 道具 - 582 で引く（v1.0.4 は 402 こ）
SPECIES = 0x9C5278          # gSpeciesInfo（0x108 バイトおき）、+0x98 が teachableLearnset（FFFF で終わる）
SPECIES_V105 = 0xACE38C
N_SPECIES = 1575
TEACH_LO, TEACH_HI = 0xA416E4, 0xA5D094    # v1.0.4 の teachableLearnset が並んでいる所（ほかのデータは入っていない）


def _tr():
    if not hasattr(_tr, 'd'):
        lines = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tr', 'manual_v105_save.txt'),
                     encoding='utf-8').read().split('\n')
        _tr.d = {l[3:]: lines[i + 1] for i, l in enumerate(lines) if l.startswith('@@ ')}
    return _tr.d


def lit(r, off, old, new):
    """プログラムの定数（4 バイト）を書きかえる"""
    r.put(off, struct.pack('<I', new), struct.pack('<I', old))


def imm8(r, off, op, old, new):
    """Thumb の movs/cmp rX, #imm8 の imm を書きかえる（op は 'movs' か 'cmp'）"""
    h = struct.unpack_from('<H', r.src, off)[0]
    assert h >> 11 == {'movs': 4, 'cmp': 5}[op] and h & 0xFF == old, (hex(off), hex(h), op, old)
    r.put(off, struct.pack('<H', (h & 0xFF00) | new), struct.pack('<H', h))


def _u16list(d, p):
    p -= R
    out = []
    while True:
        v = struct.unpack_from('<H', d, p)[0]
        if v == 0xFFFF:
            return out
        out.append(v)
        p += 2


def patch_tms(r, enc, alloc_raw, tw):
    d5 = open(V105, 'rb').read()
    n = 0
    # --- v1.0.5 の わざマシン197〜226（道具 984〜1013・わざ）
    new_tms = [struct.unpack_from('<HH', d5, TMHM_V105 + 4 * i) for i in range(N_TM_OLD + 1, N_TM_NEW + 1)]
    assert [it for it, mv in new_tms] == list(range(N_ITEMS, N_ITEMS_NEW))
    old_pairs = [struct.unpack_from('<HH', r.src, TMHM + 4 * i) for i in range(N_TM_OLD + 1)]
    assert old_pairs[0] == (0, 0) and old_pairs[1] == (582, 264) and old_pairs[196] == (983, 248)
    assert [struct.unpack_from('<HH', d5, TMHM_V105 + 4 * i) for i in range(N_TM_OLD + 1)] == old_pairs

    # --- 道具の表を のばして あき領域へ（いまの中身 r.d を写す。0〜983 は そのまま）
    E = 0x30
    tbl = bytearray(r.d[ITEMS:ITEMS + E * N_ITEMS])
    tmpl = bytes(r.d[ITEMS + E * 983:ITEMS + E * 984])       # わざマシン196 を ひな形に（使う関数・ポケット・アイコン）
    for k, (item, move) in enumerate(new_tms):
        e5 = d5[ITEMS_V105 + E * item:ITEMS_V105 + E * (item + 1)]
        e = bytearray(tmpl)
        e[0:4] = e5[0:4]                                       # ねだん
        e[0x1C:0x24] = e5[0x1C:0x24]                           # もちもの・ポケット・ならび順・タイプ など（ポインタでない所）
        nm = tw.alloc(enc('わざマシン%d' % (N_TM_OLD + 1 + k)))
        dp = struct.unpack_from('<I', e5, 0xC)[0] - R
        den = d5[dp:dp + 200].split(b'\xff')[0]
        from charmap import dec
        jp = _tr()[dec(den).replace('\n', '\\n')]
        de = tw.alloc(enc(jp))
        struct.pack_into('<I', e, 0xC, R + de)
        struct.pack_into('<I', e, 0x14, R + nm)
        struct.pack_into('<I', e, 0x18, R + nm)                # 複数形も同じ（patch_item_plural と同じ）
        assert e[0x1E] == tmpl[0x1E] and e[0x24:0x30] == tmpl[0x24:0x30], item
        tbl += e
    for _ in range(N_ITEMS_NEW, N_ITEMS_TABLE):
        tbl += r.d[ITEMS:ITEMS + E]                            # 0 番（なし）の写し
    new_items = alloc_raw(tw, bytes(tbl))
    # 表を指す定数（プログラムの中）：先頭 24・+0x1C 12・+0x20〜0x22 3（0x734 の 0x88CD001 は ヘッダーの中の別の値）
    import numpy as np
    a = np.frombuffer(r.src[:0x2E0000], dtype=np.uint32)
    refs = {}
    for fo in (0, 0x1C, 0x20, 0x21, 0x22):
        for i in np.nonzero(a == R + ITEMS + fo)[0].tolist():
            refs[i * 4] = fo
    assert len(refs) == 39, len(refs)
    for o, fo in sorted(refs.items()):
        lit(r, o, R + ITEMS + fo, R + new_items + fo)
        n += 1
    # 「番号 < 984」：movs rX,#0xF6; …; lsls rX,#2 → #0xFE（1016）
    #   0x1B5534 などは別の物（構造体の +0x3D8）、0x24640E は エラー表示の行の番号なので さわらない。
    #   クラフト（0x8113000〜0x8118000）は 道具ごとのレシピの表（0x57C640、984 こ）と
    #   作業用の入れ物（+0x2228 から 984 バイト）を使うので、984 のまま（新しい わざマシンは つくれない・ざいりょうにならない）
    for o in (0x100CAE, 0x11D262, 0x11D35A, 0x11D39A, 0x189AB8, 0x18A0B0, 0x18A10C, 0x18A20C, 0x18A252, 0x18A3A6,
              0x18A46C, 0x18AC74, 0x18B1A4, 0x18B1F8, 0x18B298, 0x18B328, 0x18B3AE, 0x18B410, 0x18B458, 0x18B538,
              0x18B580, 0x18B5C4, 0x18B60C, 0x18B67C, 0x18B6C0, 0x18B718, 0x18B7C4, 0x18B840, 0x18B884, 0x18B900,
              0x18BAAE, 0x18BB22, 0x1F18E8, 0x22F9FC, 0x22FB30, 0x22FB8E, 0x24FAC0):
        imm8(r, o, 'movs', 0xF6, N_ITEMS_TABLE // 4)
        n += 1
    # 「番号 - 1 <= 982」の定数 → 1012（1013 まで）。クラフトの所（0x113AF8〜0x116C5C の 11 か所）は 982 のまま
    for o in (0x18BA00, 0x18C8F8, 0x18C9A4, 0x18CA60, 0x18CC84, 0x19020C, 0x197E30, 0x20F510, 0x223430, 0x22FAA4):
        lit(r, o, N_ITEMS - 2, N_ITEMS_NEW - 2)
        n += 1
    lit(r, 0x20F514, N_ITEMS - 1, N_ITEMS_NEW - 1)             # 道具のランダマイザー：1〜983 → 1〜1013 から えらぶ回数
    n += 1

    # --- gTMHMItemMoveIds を 227 こに
    tmhm = b''.join(struct.pack('<HH', *p) for p in old_pairs + new_tms)
    new_tmhm = alloc_raw(tw, tmhm)
    for o, fo in ((0x72A4, 0), (0x24644C, 0), (0x100DC8, 4), (0x11D318, 4), (0x1B8AC4, 4), (0x1B8B4C, 4),
                  (0x1E374C, 4), (0x725D0, 6)):
        lit(r, o, R + TMHM + fo, R + new_tmhm + fo)
        n += 1
    # 表を 196 こ まわる所：movs rX,#0xC4; lsls rX,#2（表の終わり）
    for o in (0x72304, 0x100C7E, 0x11D2D8, 0x1B8A68, 0x1B8AE2, 0x1E3426):
        imm8(r, o, 'movs', N_TM_OLD, N_TM_NEW)
        n += 1
    imm8(r, 0x719A, 'movs', N_TM_OLD, N_TM_NEW)                # Random() % 196 + 1（ランダムな わざマシン）

    # --- switch の表（道具 - 582 → わざマシンの番号 u8 ／ わざ u16、わざ - 5 → 道具 u16）
    idx = {it: i for i, (it, mv) in enumerate(old_pairs + new_tms) if i}
    mv_of = {it: mv for it, mv in old_pairs[1:] + new_tms}
    span = N_ITEMS_NEW - TM01                                   # 432
    t_idx = bytes(idx.get(TM01 + i, 0) for i in range(span))
    t_mv = struct.pack('<%dH' % span, *[mv_of.get(TM01 + i, 0) for i in range(span)])
    old_idx = bytes(idx.get(TM01 + i, 0) for i in range(402))
    old_mv = struct.pack('<402H', *[mv_of.get(TM01 + i, 0) for i in range(402)])
    it_of = {mv: it for it, mv in old_pairs[1:] + new_tms}
    mlo, mhi = 5, max(it_of)
    assert mlo == min(it_of) and mhi == 845
    t_it = struct.pack('<%dH' % (mhi - mlo + 1), *[it_of.get(m, 0) for m in range(mlo, mhi + 1)])
    old_it = struct.pack('<733H', *[{mv: it for it, mv in old_pairs[1:]}.get(m, 0) for m in range(5, 738)])
    a_idx, a_mv, a_it = alloc_raw(tw, t_idx), alloc_raw(tw, t_mv), alloc_raw(tw, t_it)
    for t, refs_ in ((0x5609E8, (0xD44CC,)), (0x8D4068, (0x18BA0C,)), (0x8D4630, (0x18BB08,)), (0x8D4DA8, (0x18D2D0,)),
                     (0x8D7A54, (0x191D78,)), (0xFA95F4, (0x242A54, 0x2441F0, 0x246458, 0x247678))):
        assert r.src[t:t + 402] == old_idx, hex(t)
        for o in refs_:
            lit(r, o, R + t, R + a_idx)
            n += 1
    for t, refs_ in ((0x8D430C, (0x18BBB8,)), (0xF9945C, (0x22E544,)), (0xFAB9F4, (0x258B14, 0x25E1D8, 0x25E354)),
                     (0x11E0C84, (0x28523C,))):
        assert r.src[t:t + 804] == old_mv, hex(t)
        for o in refs_:
            lit(r, o, R + t, R + a_mv)
            n += 1
    for t, refs_ in ((0x943F14, (0x194480,)), (0xFAB438, (0x253C10,))):
        assert r.src[t:t + len(old_it)] == old_it, hex(t)
        for o in refs_:
            lit(r, o, R + t, R + a_it)
            n += 1
    # 表の大きさの確かめ：movs rX,#0xC9; lsls rX,#1（402）→ #0xD8（432）
    for o in (0xD4484, 0x18B9C4, 0x18B9E4, 0x18BADA, 0x18D28C, 0x191D10, 0x242A1E, 0x244126, 0x246388, 0x2463B2,
              0x247594, 0x2475CA, 0x18BB54, 0x22E4F6, 0x258AFA, 0x25E1BE, 0x25E2E2, 0x2851F8):
        imm8(r, o, 'movs', 0xC9, span // 2)
        n += 1
    # わざ → 道具：movs rX,#0xB7; lsls rX,#2（わざ - 5 <= 732）→ #0xD2（840）
    for o in (0x194318, 0x253A34):
        imm8(r, o, 'movs', 0xB7, (mhi - mlo) // 4)
        n += 1
    assert (mhi - mlo) % 4 == 0
    # わざマシンの番号を見る所：「番号 - 1 <= 195」（わざマシン）→ 225、「番号 > 196」（ひでんマシン）→ 226
    for o in (0x18B9D8, 0x18B9F8):
        imm8(r, o, 'cmp', N_TM_OLD - 1, N_TM_NEW - 1)
        n += 1
    for o in (0x18BAEC, 0x18D2A8, 0x191D24, 0x24413A, 0x2475A6, 0x2475DE):
        imm8(r, o, 'cmp', N_TM_OLD, N_TM_NEW)
        n += 1

    # --- おぼえられるポケモン（teachableLearnset）：v1.0.5 で足された わざ（わざマシン197〜226 の 30 こ）を入れる
    news = set(mv for it, mv in new_tms)
    lists = {}          # 古いポインタ → 新しい中身
    users = {}          # 古いポインタ → 種族の +0x98 の所
    for s in range(N_SPECIES):
        o4 = SPECIES + 0x108 * s + 0x98
        p4 = struct.unpack_from('<I', r.src, o4)[0]
        if not (R + TEACH_LO <= p4 < R + TEACH_HI):
            continue
        p5 = struct.unpack_from('<I', d5, SPECIES_V105 + 0x108 * s + 0x98)[0]
        l4, l5 = _u16list(r.src, p4), _u16list(d5, p5)
        assert set(l4) <= set(l5) and set(l5) - set(l4) <= news, s
        if p4 in lists:
            assert lists[p4] == l5 or set(l5) == set(lists[p4]), s
        lists.setdefault(p4, l5)
        users.setdefault(p4, []).append(o4)
    # 並んでいる所を 前から書きなおす（入らない分は あき領域へ）
    pos = TEACH_LO
    region = bytearray(r.src[TEACH_LO:TEACH_HI])
    newptr = {}
    for p4 in sorted(lists):
        b = struct.pack('<%dH' % (len(lists[p4]) + 1), *(lists[p4] + [0xFFFF]))
        if pos + len(b) <= TEACH_HI:
            region[pos - TEACH_LO:pos - TEACH_LO + len(b)] = b
            newptr[p4] = pos
            pos += len(b)
        else:
            newptr[p4] = alloc_raw(tw, b)
    r.put(TEACH_LO, bytes(region), r.src[TEACH_LO:TEACH_HI])
    for p4, os_ in users.items():
        for o4 in os_:
            r.put(o4, struct.pack('<I', R + newptr[p4]), struct.pack('<I', p4))
            n += 1
    return n


# ---------------------------------------------------------------- PC のボックス 21 箱（tools_ja/boxes21.c）
import re, subprocess, tempfile

C_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boxes21.c')
# v1.0.4 の関数（boxes21.c から呼ぶ）
C_SYMS = {'GetBoxMonData3': 0x081EA965, 'SetBoxMonData': 0x081E7B19, 'ZeroBoxMonData': 0x081E73E9,
          'BoxMonToMon': 0x081EDDFD, 'Memcpy': 0x08002239, 'HandleSavingData': 0x08220DB5,
          'TryWriteSpecialSaveSector': 0x082213C9, 'ReadFlash': 0x08005D09, 'GetCurrentBoxId': 0x081FEEA5,
          'ChooserUpdate': 0x082660E9, 'CalculatePlayerPartyCount': 0x08194501}
# まるごと C の関数に かえる v1.0.4 の関数（pokemon_storage_system.c）
REDIRECT = {0x1FEB10: 'CountMonsInBox', 0x1FEB68: 'GetFirstFreeBoxSpot', 0x1FEEB0: 'GetBoxMonDataAt',
            0x1FEEF0: 'SetBoxMonDataAt', 0x1FEF34: 'GetCurrentBoxMonData', 0x1FEF70: 'SetCurrentBoxMonData',
            0x1FEFAC: 'GetAndCopyBoxMonDataAt', 0x1FEFF0: 'SetBoxMonAt', 0x1FF030: 'ZeroBoxMonAt',
            0x1FF06C: 'BoxMonAtToMon', 0x1FF0AC: 'GetBoxedMonPtr', 0x1FF0E0: 'GetBoxNamePtr',
            0x1FF1AC: 'CheckFreePokemonStorageSpace', 0x1FF1F4: 'CheckBoxMonSanityAt',
            0x1FF24C: 'CountStorageNonEggMons', 0x1FF2B4: 'AnyStorageMonWithMove', 0x1FF480: 'TakeChosenBoxMon',
            0x261BB8: 'SetUpScrollToBox', 0x266340: 'Box21_ChooserMove',
            0x1E8C4C: 'Box21_BoxesFull', 0x1EBD34: 'Box21_PartyAndBoxesFull'}
# 「ベース + 4 + 箱×2400 + 場所×80」でポケモンを指す所（2 つの命令を bl にかえる）
#   (2 つの命令の頭, 'pre'/'post', 足し算の dst, ずれのレジスタ)
#   pre：1 つめの命令を先にして、2 つめ（adds）の代わりに 変換。post：1 つめが adds、2 つめを あとに
SITES = [
    (0x11F95A, 'pre', 'r0', 'r4'), (0x11F968, 'pre', 'r0', 'r4'),          # 0x811F8D4（全部の箱）
    (0x11FB94, 'pre', 'r0', 'r7'), (0x11FBDE, 'post', 'r0', 'r3'),         # 0x811FB08（デバッグ用）
    (0x1204DA, 'pre', 'r0', 'r7'), (0x12051E, 'post', 'r0', 'r3'),         # 0x8120480
    (0x1A512E, 'pre', 'r0', 'r12'), (0x1A5142, 'pre', 'r0', 'r12'), (0x1A5156, 'pre', 'r0', 'r12'),   # 0x81A50A8
    (0x229DBE, 'pre', 'r4', 'r5'),                                          # 0x8229D88
    (0x263956, 'post', 'r0', 'r3'),                                         # SetPlacedMonData
    (0x263AE4, 'pre', 'r0', 'r3'), (0x265A86, 'pre', 'r0', 'r3'), (0x2683FC, 'pre', 'r0', 'r3'),
    (0x269030, 'pre', 'r0', 'r3'), (0x269172, 'pre', 'r0', 'r3'), (0x269386, 'pre', 'r0', 'r3'),
    (0x2697D4, 'pre', 'r0', 'r3'),
    (0x1FED56, 'post', 'r0', 'r4'),                                         # ResetPokemonStorageSystem のクリア
]
LOOP_END = (0x11F9C4, 0x1FEDD4, 0x229E18)            # 0x8CA4（4 + 14×2400）→ 4 + 22×2400
FUSION = {0x83D0: 0xE0, 0x8424: 0x134}                # 合体のポケモン（+0x83D0 → +0xE0）
FUSION_LITS = (0x24D1F0, 0x24D6B4, 0x24E82C, 0x24E830, 0x24EA24, 0x250764, 0x250768, 0x256C38, 0x25E92C,
               0x25F260, 0x25F26C)
WALL_LITS = (0x1FEDE4, 0x2646F4, 0x264770, 0x268FDC, 0x269A50)   # かべがみ +0x83C2 → +0xCA
OLD_HEAP, NEW_HEAP, HEAP_CUT = 0x02019418, 0x0201A318, 0xF00


def _c_asm(syms):
    out = subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-Os', '-mlong-calls', '-ffreestanding',
                          '-fno-builtin', '-fomit-frame-pointer', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
                          '-fno-exceptions', '-S', C_SRC, '-o', '-'], check=True, capture_output=True, text=True).stdout
    keep = [l for l in out.split('\n') if not l.strip().startswith(
        ('.file', '.ident', '.addrsig', '.section', '.eabi_attribute', '.cpu', '.syntax', '.fpu', '.arch'))]
    return ''.join('.set %s, 0x%X\n' % kv for kv in syms.items()) + '\n'.join(keep)


def _symbols(src, off):
    """src を off に置いたときの 関数の ROM オフセット"""
    with tempfile.TemporaryDirectory() as t:
        s, o, e = (os.path.join(t, n) for n in ('a.s', 'a.o', 'a.elf'))
        open(s, 'w').write('.syntax unified\n.thumb\n.text\n' + src + '\n')
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-c', s, '-o', o], check=True)
        subprocess.run(['ld.lld', '-Ttext=0x%X' % (R + off), '-e', '0', o, '-o', e], check=True, stderr=subprocess.DEVNULL)
        nm = subprocess.run(['llvm-nm', e], check=True, capture_output=True, text=True).stdout
    return {l.split()[2]: int(l.split()[0], 16) - R for l in nm.split('\n') if len(l.split()) == 3}


def _veneer(r, at, target):
    """at（関数の頭）を target（Thumb）へ飛ぶ ARM の中つぎにする（r0〜r3 は こわさない）。14〜16 バイト"""
    if at % 4 == 0:
        b = struct.pack('<HHIII', 0x4778, 0x46C0, 0xE59FC000, 0xE12FFF1C, R + target + 1)
    else:
        b = struct.pack('<HIII', 0x4778, 0xE59FC000, 0xE12FFF1C, R + target + 1)
    r.put(at, b, r.src[at:at + len(b)])


def _ins_text(r, at):
    """at の Thumb の 1 命令を アセンブリの文にする（llvm-objdump）"""
    with tempfile.TemporaryDirectory() as t:
        b, o = os.path.join(t, 'a.bin'), os.path.join(t, 'a.o')
        open(b, 'wb').write(r.src[at:at + 2])
        subprocess.run(['llvm-objcopy', '-I', 'binary', '-O', 'elf32-littlearm', b, o], check=True)
        out = subprocess.run(['llvm-objdump', '-D', '--triple=thumbv4t-none-eabi', '-j', '.data', o],
                             capture_output=True, text=True).stdout
    line = [l for l in out.split('\n') if re.match(r'\s*0:', l)][0]
    parts = line.split('\t')
    ins = ' '.join(parts[1:]).split('@')[0].strip()
    assert not re.search(r'\bpc\b|^b|^bl', ins), (hex(at), ins)
    return ins


def _site(r, at, kind, rd, ro, fromoff):
    """at の 2 命令（4 バイト）を bl stub にかえる。stub は rd = Box21_FromOff(ro) をして ほかのレジスタを こわさない"""
    first, second = _ins_text(r, at), _ins_text(r, at + 2)
    if kind == 'pre':
        pre, post = first, ''
        assert re.match(r'adds?\s+%s, ' % rd, second), (hex(at), second)
    else:
        pre, post = '', second
        assert re.match(r'adds?\s+%s, ' % rd, first), (hex(at), first)
    lo = rd in ('r0', 'r1', 'r2', 'r3')
    mov = lambda d, s_: ('adds %s, %s, #0' % (d, s_)) if int(d[1:]) < 8 and int(s_[1:]) < 8 else ('mov %s, %s' % (d, s_))
    src = '''
        %s
        push {r0, r1, r2, r3, lr}
        %s
        mov r1, r12
        push {r1}
        ldr r3, =0x%X
        bl 9f
        pop {r1}
        mov r12, r1
        %s
        pop {r0, r1, r2, r3}
        %s
        %s
        pop {pc}
    9:  bx r3
        .ltorg
    ''' % (pre, mov('r0', ro), R + fromoff + 1, ('str r0, [sp, #%d]' % (4 * int(rd[1:]))) if lo else mov(rd, 'r0'),
           '', post)
    stub = r.add_code(src, near=at)
    r.long_bl(at, stub, r.src[at:at + 4])


def patch_boxes(r, enc, alloc_raw, tw):
    n = 0
    # ---- LoadGameSave（0x822115C）の頭の 4 命令を写した 呼び出し口（C から 元の LoadGameSave として呼ぶ）
    assert r.src[0x22115C:0x221164] == bytes.fromhex('f0b54546de465746')   # push {r4-r7,lr}; mov r5,r8; mov lr,r11; mov r7,r10
    tramp = r.add_code('''
        push {r4, r5, r6, r7, lr}
        mov r5, r8
        mov lr, r11
        mov r7, r10
        ldr r3, =0x%X
        bx r3
        .ltorg
    ''' % (R + 0x221164 + 1))
    syms = dict(C_SYMS, LoadGameSaveOrig=R + tramp + 1)
    src = _c_asm(syms)
    coff = r.add_code(src)
    S = _symbols(src, coff)
    if os.environ.get('JP_BOX21_SYMS'):
        with open(os.environ['JP_BOX21_SYMS'], 'w') as f:
            for k, v in sorted(S.items(), key=lambda kv: kv[1]):
                f.write('%s %08X\n' % (k, v))
    # ---- まるごと かえる関数
    for at, name in REDIRECT.items():
        _veneer(r, at, S[name])
        n += 1
    # ---- ポケモンを指す計算
    for at, kind, rd, ro in SITES:
        _site(r, at, kind, rd, ro, S['Box21_FromOff'])
        n += 1
    for o in LOOP_END:
        lit(r, o, 0x8CA4, 4 + 22 * 2400)
    # ---- ResetPokemonStorageSystem（0x81FED44）：はじめにビューを空に、名前 22・かべがみ 22
    stub = r.add_code('''
        push {r0, r1, r2, r3, lr}
        ldr r3, =0x%X
        bl 9f
        pop {r0, r1, r2, r3}
        pop {r3}
        mov lr, r3
        movs r3, #0
        push {r4, r5, r6, r7, lr}
        ldr r6, =0x030054E0
        ldr r0, [r6]
        ldr r1, =0x%X
        bx r1
    9:  bx r3
        .ltorg
    ''' % (R + S['Box21_Invalidate'] + 1, R + 0x1FED4C + 1))
    r.put(0x1FED44, struct.pack('<HHI', 0x4B00, 0x4718, R + stub + 1), bytes.fromhex('0023f0b5204e3068'))
    lit(r, 0x1FEDDC, 0x8344, 4)                 # 名前
    imm8(r, 0x1FED8C, 'cmp', 0xF, 22 + 1)       # 1〜22
    # 名前の番号：箱 15〜21（14 は あき）は「ボックス15〜21」に（movs r1, r4 ; movs r3, #2 → bl）
    nstub = r.add_code('''
        movs r1, r4
        cmp r4, #16
        blo 1f
        subs r1, #1
    1:  movs r3, #2
        bx lr
    ''')
    r.long_bl(0x1FED7E, nstub, bytes.fromhex('21000223'))
    lit(r, 0x1FEDE4, 0x83C2, 0xCA)              # かべがみ
    imm8(r, 0x1FEDA4, 'cmp', 0xE, 22)
    # ---- かべがみ・合体
    for o in WALL_LITS[1:]:
        lit(r, o, 0x83C2, 0xCA)
    for o in (0x26466C, 0x26470E, 0x268EB2, 0x269938):     # かべがみの「箱 <= 13」
        imm8(r, o, 'cmp', 0xD, 21)
    for o in FUSION_LITS:
        v = u32(r, o)
        lit(r, o, v, FUSION[v])
    # ---- PC の画面：となりの箱へ（14 を とばして 0〜21 を回る）
    NOP = b'\xc0\x46'
    r.long_bl(0x26A8FE, S['Box21_NextCur'], r.src[0x26A8FE:0x26A902])       # 右：いまの箱 + 1
    r.put(0x26A902, NOP * 9, r.src[0x26A902:0x26A914])
    assert r.src[0x26A956:0x26A964] == bytes.fromhex('013800040014236842 1c00d10e30'.replace(' ', ''))[:14], r.src[0x26A956:0x26A964].hex()
    r.long_bl(0x26A952, S['Box21_PrevCur'], r.src[0x26A952:0x26A956])       # 左：いまの箱 - 1
    r.put(0x26A956, b'\x23\x68' + NOP * 6, r.src[0x26A956:0x26A964])       # ldr r3, [r4]
    # ---- 箱を えらぶ画面（5×3 の 14 → 6×4 の 21）
    def b_to(at, to):
        o = (to - (at + 4)) >> 1
        assert -1024 <= o < 1024
        return struct.pack('<H', 0xE000 | (o & 0x7FF))
    old_c = r.src[0x2660FC:0x26611C]
    assert r.src[0x266112:0x266116] == bytes.fromhex('2022ab5e'), r.src[0x266112:0x266116].hex()
    r.put(0x2660FC, b'\x30\x00', old_c[0:2])                                   # movs r0, r6
    r.long_bl(0x2660FE, S['Box21_ChooserX'], old_c[2:6])
    r.put(0x266102, b'\x04\x00\x30\x00', old_c[6:10])                       # movs r4, r0 ; movs r0, r6
    r.long_bl(0x266106, S['Box21_ChooserY'], old_c[10:14])
    r.put(0x26610A, b'\x20\x22\xab\x5e' + NOP * 7, old_c[14:32])             # movs r2, #0x20 ; ldrsh r3, [r5, r2]
    o = r.src[0x26153A:0x261556]                                               # 手の カーソルの場所（場所 3）
    r.put(0x26153A, b'\x30\x00', o[0:2])                                       # movs r0, r6
    r.long_bl(0x26153C, S['Box21_ChooserX'], o[2:6])
    r.put(0x261540, b'\x28\x80\x30\x00', o[6:10])                           # strh r0, [r5] ; movs r0, r6
    r.long_bl(0x261544, S['Box21_ChooserY'], o[10:14])
    r.put(0x261548, b'\x40\x38' + NOP * 6, o[14:28])                          # subs r0, #64（このあと +0x32 / +0x2A）
    r.long_bl(0x2661C2, S['Box21_ChooserDraw'], r.src[0x2661C2:0x2661C6])     # 立方体を かく
    r.put(0x2661C6, b_to(0x2661C6, 0x266214), r.src[0x2661C6:0x2661C8])
    r.long_bl(0x266F82, S['Box21_ChooserClear'], r.src[0x266F82:0x266F86])    # けす
    r.put(0x266F86, b'\x00\x27' + b_to(0x266F88, 0x266FCA), r.src[0x266F86:0x266F8A])   # movs r7, #0 ; b
    for o in (0x26856C, 0x26A42E, 0x26A688):          # 「新しい箱 <= 13 なら いまの箱に」
        imm8(r, o, 'cmp', 0xD, 21)
    imm8(r, 0x26258E, 'cmp', 0xD, 21)
    # ---- ポケモンの なまえを つける画面の 字数 12 → 10（箱の中では ニックネームの 11・12 文字めを持たないので、
    #      入れられないようにする。日本語の ポケモンの なまえは 6 文字まで）。sMonNamingScreenTemplate.maxChars
    r.put(0x981DE9, b'\x0a', b'\x0c')
    # ---- ほかの「ぜんぶの箱」の ループ（14 は 0・タマゴを かえすので とばされる）
    for o in (0x1954C6, 0x1C0BB4, 0x1C11B0, 0x1C130C, 0x1FF97C, 0x20217E, 0x2084E2):
        imm8(r, o, 'cmp', 0xE, 22)
    for o in (0x202118, 0x20847C):
        imm8(r, o, 'cmp', 0xD, 21)
    # つかまえた ポケモンを PC へ（0x81EBAA0）：となりの箱へ（14 を とばす）
    o = r.src[0x1EBB1E:0x1EBB2C]
    assert o == bytes.fromhex('01373b000e3b5a1e93415b421f40'), o.hex()
    r.put(0x1EBB1E, b'\x38\x00', o[0:2])                                      # movs r0, r7
    r.long_bl(0x1EBB20, S['Box21_Next'], o[2:6])
    r.put(0x1EBB24, b'\x07\x00' + NOP * 3, o[6:14])                           # movs r7, r0                 # にがす前の「ひでんわざ」さがし（14 は 0 をかえす）
    # ---- 「PC の中のポケモンか」の確かめ（SetBoxMonData の中 0x81E7BEA・IsFromPC 0x8100DEC）→ ビューの中か
    META = 0x0203EEC0
    lit(r, 0x1E7EB8, 0x030054E0, META + 0x0C)          # m->viewBase
    lit(r, 0x1E7EBC, 0x8560, 2 * 2400)
    lit(r, 0x100E4C, 0x030054E0, META + 0x10)          # m->viewBase4
    lit(r, 0x100E48, 0x8344, 4 + 2 * 2400)
    # ---- 保存・読みこみ
    r.long_bl(0x220F2A, S['Box21_SaveWrap'], r.src[0x220F2A:0x220F2E])
    r.long_bl(0x222136, S['Box21_SaveWrap'], r.src[0x222136:0x22213A])
    r.put(0x22115C, struct.pack('<HHI', 0x4B00, 0x4718, R + S['Box21_LoadWrap'] + 1), r.src[0x22115C:0x221164])
    # PokemonStorage の 9 区画め（13 番）の大きさ：0x960 → 0x81F0 - 8×0xF80
    assert struct.unpack_from('<HH', r.src, 0xF94F68 + 13 * 4) == (0x7C00, 0x960)
    r.put(0xF94F68 + 13 * 4 + 2, struct.pack('<H', 0x81F0 - 8 * 0xF80), struct.pack('<H', 0x960))
    # ---- RAM：保存ブロックの乱数のずれをやめる（0 に）、ヒープの頭を 3840 バイトけずる、ひみつきちを消す所をやめる
    imm8(r, 0x1A4A5C, 'movs', 0x7C, 0)
    imm8(r, 0x1A4AFC, 'movs', 0x7C, 0)
    import numpy as np
    a = np.frombuffer(r.src[:0x2E0000], dtype=np.uint32)
    hl = [i * 4 for i in np.nonzero(a == OLD_HEAP)[0].tolist()]
    assert len(hl) == 11, hl
    for o in hl:
        lit(r, o, OLD_HEAP, NEW_HEAP)
    for o in (0x188470, 0x19DD5C, 0x1A4BC0, 0x1A7E4C, 0x218068, 0x27836C):    # InitHeap(gHeap, 0x1C100)
        lit(r, o, 0x1C100, 0x1C100 - HEAP_CUT)
    r.put(0x1C03FA, b'\xc0\x46\xc0\x46', r.src[0x1C03FA:0x1C03FE])   # bl ClearSecretBases → nop
    return n
