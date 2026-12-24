"""v1.0.5 の「そらをとぶ を 行き先の一覧 1 つにまとめた」（v105_fly）を v1.0.4 の日本語版に足す。

  build.py から  v105_fly.patch(r, enc, alloc_raw, tw)  で呼ぶ（v105_code のあと）。

  v1.0.4 と v1.0.5 をハーネスで動かしてくらべた結果（変わったのは てもちの画面の「そらをとぶ」だけ）
    - STARTメニューの地図（v1.0.4「Region Map」／v1.0.5「Fly」）・タウンマップ（だいじなもの）・かべの地図（見るだけ）は
      どちらの版も同じ Journey の地図（上に「カントー」の帯、行ける所は みどりの点）で、行き先・名前・とべる所も同じ。
      （名前と説明の書きかえは v105_ui がしている）
    - てもちの画面で ポケモンの「そらをとぶ」をえらぶと、v1.0.4 は ファイアレッドのままの別の地図
      （「どこへ とびますか？」の帯・ピンクの点）を出していた。v1.0.5 は ここも STARTメニューと同じ Journey の地図を出す。
      えらんだあとは どちらも てもちの ポケモンで とぶ（ポケモンが出てくる 黒い帯 → とりに のって とぶ）。
      B で やめると てもちの画面にもどる。
  v1.0.5 のしくみ（逆アセンブルで確かめた）
    - てもちの「そらをとぶ」の exitCallback が 0x081843FD（Journey の地図をひらく。もどり先 0x0828ACA5 =
      てもちの画面にもどる・とぶ もーど 1）になった（v1.0.4 では ファイアレッドの地図 0x082178D5）
    - Journey の地図で行き先をえらんだとき、フラグ（v1.0.4 の 0x0200491C、v1.0.5 の 0x02026524）を
      「もどり先が てもちの画面でなければ 1」にする（v1.0.4 はいつも 1）。0 のときは そのあとの
      フィールドのコールバック（v1.0.4 の 0x08155DB9）が てもちの ポケモンで とぶ（ファイアレッドの地図のときと同じ）。
  v1.0.4 でやること
    1. てもちの「そらをとぶ」の exitCallback の定数 0x25AB78（0x082178D5）を、新しい関数（Journey の地図を
       もどり先 0x0825DBDD〈てもちの画面にもどる〉・とぶ もーど 1 でひらく）にする
    2. Journey の地図で行き先をえらんだ所（0x1611D6 の bl 0x08217C7C、地図の入れ物を すてる前）を、
       フラグ 0x0200491C を「もどり先が 0x0825DBDD でなければ 1、なら 0」にしてから 0x08217C7C へ行く関数への bl にし、
       あとの「フラグ = 1」（0x1611FA の strb）を nop にする
  文は ふえない（地図の文は STARTメニューの地図と同じものを使う）
"""
import struct

R = 0x08000000

# v1.0.4 の場所
FLYMAP_PTR = 0x02004B9C          # Journey の地図の入れ物へのポインタ（+0 もどり先、+4 とぶ もーど）
FLYMAP_OPEN = 0x16100C           # Journey の地図をひらく(もどり先)（STARTメニュー・タウンマップと同じ）
FROM_MAP_FLAG = 0x0200491C       # 1：Journey の地図から（トゲトゲの とり）／0：てもちの ポケモンで とぶ
PARTY_RETURN = 0x0825DBDD        # てもちの画面にもどる（ファイアレッドの地図の B と同じ）
PARTY_FLY_LIT = 0x25AB78         # てもちの「そらをとぶ」の exitCallback（ldr r3 at 0x25AB1E → str r3,[r7,#8]）
OLD_FLYMAP_CB2 = 0x082178D5      # ファイアレッドの地図（v1.0.4 の てもちの そらをとぶ）
CHOSEN_BL = 0x1611D6             # 行き先をえらんだ所の bl 0x08217C7C
CHOSEN_BL_TARGET = 0x217C7C
FLAG_STRB = 0x1611FA             # strb r2,[r3]（r2 = 1, r3 = 0x0200491C）

OPEN_FROM_PARTY = """
    push {lr}
    ldr r0, =0x%(ret)08X
    ldr r3, =0x%(open)08X
    bl 9f
    ldr r3, =0x%(ptr)08X
    ldr r3, [r3]
    cmp r3, #0
    beq 1f
    movs r2, #1
    str r2, [r3, #4]
1:  pop {r0}
    bx r0
9:  bx r3
    .ltorg
"""

SET_FLAG_THEN_FREE = """
    ldr r1, =0x%(ptr)08X
    ldr r1, [r1]
    movs r3, #1
    cmp r1, #0
    beq 2f
    ldr r1, [r1]
    ldr r2, =0x%(ret)08X
    cmp r1, r2
    bne 2f
    movs r3, #0
2:  ldr r2, =0x%(flag)08X
    strb r3, [r2]
    ldr r3, =0x%(next)08X
    bx r3
    .ltorg
"""


def _bl(at, target):
    o = (target - (at + 4)) >> 1 & 0x3FFFFF
    return struct.pack('<HH', 0xF000 | (o >> 11), 0xF800 | (o & 0x7FF))


def _src(r, off, b):
    assert bytes(r.src[off:off + len(b)]) == b, 'v1.0.4 の中身がちがう %X: %s' % (off, r.src[off:off + len(b)].hex())


def patch(r, enc, alloc_raw, tw):
    n = 0
    v = dict(ret=PARTY_RETURN, open=R + FLYMAP_OPEN + 1, ptr=FLYMAP_PTR, flag=FROM_MAP_FLAG,
             next=R + CHOSEN_BL_TARGET + 1)

    # v1.0.4 の元のバイトを確かめる
    _src(r, PARTY_FLY_LIT, struct.pack('<I', OLD_FLYMAP_CB2))
    _src(r, 0x25AB1E, b'\x16\x4b')                       # ldr r3,[pc,#0x58] → 0x25AB78
    _src(r, 0x25AAFA, b'\x1d\x4b\xbb\x60')               # (0x25AAFC) str r3,[r7,#8]
    _src(r, CHOSEN_BL, _bl(CHOSEN_BL, CHOSEN_BL_TARGET))
    _src(r, FLAG_STRB - 4, b'\x01\x22\x36\x4b\x1a\x70')  # movs r2,#1 ; ldr r3,=0x0200491C ; strb r2,[r3]
    _src(r, 0x1612D4, struct.pack('<I', FROM_MAP_FLAG))
    _src(r, 0x161060, b'\x00\xb5\x05\x48')             # タウンマップの ひらき方（とぶ もーど 1）と同じ形にする
    _src(r, FLYMAP_OPEN, b'\x30\xb5\x04\x00')
    _src(r, 0x1612C4, struct.pack('<I', FLYMAP_PTR))
    _src(r, 0x217FA0, struct.pack('<I', PARTY_RETURN))   # ファイアレッドの地図の B（もどり先）

    # 1. てもちの「そらをとぶ」→ Journey の地図（もどり先は てもちの画面）
    f_open = r.add_code(OPEN_FROM_PARTY % v)
    r.put(PARTY_FLY_LIT, struct.pack('<I', R + f_open + 1), struct.pack('<I', OLD_FLYMAP_CB2))
    n += 1

    # 2. 行き先をえらんだとき、てもちから ひらいたなら フラグを 0 にする（てもちの ポケモンで とぶ）
    f_flag = r.add_code(SET_FLAG_THEN_FREE % v)
    r.long_bl(CHOSEN_BL, f_flag, _bl(CHOSEN_BL, CHOSEN_BL_TARGET))
    r.put(FLAG_STRB, b'\xc0\x46', b'\x1a\x70')
    n += 1
    return n
