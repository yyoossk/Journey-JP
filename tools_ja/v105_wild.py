"""v1.0.5 の ゲーム中の せってい「やせい しゅつげん」（Wild spawns）の 3 つめの値「オフ」を v1.0.4 の日本語版に足す。

  build.py から  v105_wild.patch(r, enc, alloc_raw, tw)  で呼ぶ（v105_code の あと）。
  v1.0.5（roms/journey_v105.gba）で しらべた動き：
    せっていの値  GetOption(0x1F)（0x81AE044）：フラグ 0x21 が立っていれば 2（オフ）、でなければ フラグ 0x4E1（もっと）。
                  SetOption：2 なら 0x21 を立てる・0x4E1 を消す。ほかは 0x21 を消して 0x4E1 を値どおりに。
                  値の名前の表 0x8FBAB70（Normal・More・Off）、説明の表 0x8FBAB64（3 つめ「Disable visible wild Pokémon
                  in grass, caves, and water.」）
    見える野生     0x81EFDAE：オフ（または フラグ 0x4A9）なら いま出ている見える野生を けして 出さない。
                  0x82E6152・0x82E6348（出す数・間かく）は「もっと」を ==1 で見る（オフは ふつうと同じ）。
    ふつうの野生   CB1_Overworld（0x81EBF74、ProcessPlayerFieldInput が入っている）の 0x81EC92A：
                  checkStandardWildEncounter のとき オフなら CheckStandardWildEncounter／StandardWildEncounter
                  （pokeemerald-expansion の field_control_avatar.c・wild_encounter.c と同じ。0x81ED3B8〜）。
                  v1.0.4 は WE_VANILLA_RANDOM が FALSE で、この所（0x8153FA4 の FlagGet(0) だけが のこる）が ない。
  v1.0.4 に同じものを書く：
    ・ゲーム中の せっていの 0x1F の項目の 値・説明の表を 3 つに、数の表（0x7ACF38+0x24+0x1F）を 3 に
    ・GetOption（0x1801F0）・SetOption（0x18036C）の 0x1F の行き先（とびさきの表 0x7ACDF8・0x7ACE98）を新しいプログラムに
    ・見える野生の 0x82A437C（FlagGet(0) の所）に オフなら けす（0x82A4386 の けす所へ）を足す
    ・0x82A36D6・0x82A36FE・0x82A37B8 の「もっと」を ==1 に（v1.0.5 と同じ）
    ・ProcessPlayerFieldInput（0x8153F08）の 0x8153FA4 に CheckStandardWildEncounter（v1.0.5 の 0x81ED3B8〜 と同じ動き）
  書きかえる所は、どれも v1.0.4 の元のバイト（r.src）を確かめてから書く。新しい文の訳は tr/manual_v105_code.txt。
"""
import struct
import v105_code
from v105_code import R, code, data, text, ptr, put_ptr, jump

OPT_WILD = 0x1F
INGAME_PAGES = 0x983F34
OPT_TABLE = 0x7ACF38
OFFON_VALS = 0x944EE8            # オフ オン（新しいゲームの せっていの表）
WILD_VALS, WILD_DESCS = 0x984370, 0x984368
GETOPT_JT, SETOPT_JT = 0x7ACDF8, 0x7ACE98

# v1.0.4 の関数・RAM
GET_OPTION_PUB = 0x180354        # GetOption（id 0xB は 0、ほかは 0x1801F0）
FLAG_GET, FLAG_SET, FLAG_CLEAR = 0x1391F0, 0x1390DC, 0x139194
VAR_GET = 0x138F94
FLAG_OFF, FLAG_MORE, FLAG_NO_ENC = 0x21, 0x4E1, 0x4A9
SB1 = 0x030054DC
GET_HEADER_ID = 0x2A1A74         # GetCurrentMapWildMonHeaderId
GET_TOD = 0x2A1BC8               # GetTimeOfDayForEncounters(headerId, area)
WILD_HEADERS = 0x09247C30        # gWildMonHeaders（100 バイトおき、+4 + tod*24 に land・water・…）
IS_LAND, IS_WATER = 0x1B31EC, 0x1B3204
TEST_AVATAR = 0x160574           # TestPlayerAvatarFlags
RANDOM, UMOD = 0x20E858, 0x0005BC   # Random32（Random() は これの 上 16 ビット）、r0 % r1
TRY_ROAMER = 0x219AE4            # TryStartRoamerEncounter
ROAMER_IDX = 0x020377DE          # gEncounteredRoamerIndex
START_ROAMER = 0x0BDEC4          # BattleSetup_StartRoamerBattle
OUTBREAK_TEST, OUTBREAK_SETUP = 0x1AB66C, 0x1AB610
TRY_GEN = 0x2A244C               # TryGenerateWildMon(info, area, flags)
START_WILD = 0x0BDD60            # BattleSetup_StartWildBattle
IS_SURFING_ENC = 0x0203CD20      # gIsSurfingEncounter
GET_MON_DATA, GET_MON_ABILITY = 0x1EC9AC, 0x1ECA9C
PARTY = 0x02036130
ITEM_HOLD_PTR = 0x166864         # ここに gItemsInfo + 0x1C（holdEffect）が入っている（v105_save が表を うつしても かわる）
MAP_HEADER = 0x02005298
OBJ_EVENTS = 0x0200495C
AVATAR = 0x02004928
REPEL_VAR = 0x4021
# CheckStandardWildEncounter の 入れ物（EWRAM の使っていない所。v105_ui・v105_battle の 0x0203FFF0〜F2 の後ろ）
#   +0 sWildEncounterImmunitySteps（u8）、+2 sPrevMetatileBehavior（u16）、+4 いまの マップ（u16。かわったら +0 を 0 に）
STATE = 0x0203FFF8


def _call(fn):
    return 'ldr r3, =0x%X\n        bl 8f' % (R + fn + 1)


def patch_option(r, enc, alloc_raw, tw):
    # --- 値の名前・説明の表を 3 つに（ふつう・もっと・オフ）
    assert struct.unpack_from('<I', r.src, INGAME_PAGES + 8)[0] == 15
    ent = ptr(r, INGAME_PAGES + 4) - R                      # v105_code が 16 こに のばした表
    n = struct.unpack_from('<I', r.d, INGAME_PAGES + 8)[0]
    rows = [e for e in range(ent, ent + 16 * n, 16) if struct.unpack_from('<I', r.d, e)[0] == OPT_WILD]
    assert len(rows) == 1, rows
    row = rows[0]
    assert struct.unpack_from('<II', r.d, row + 8) == (R + WILD_VALS, R + WILD_DESCS)
    vals = data(alloc_raw, tw, struct.pack('<3I', ptr(r, WILD_VALS), ptr(r, WILD_VALS + 4), ptr(r, OFFON_VALS)))
    descs = data(alloc_raw, tw, struct.pack('<3I', ptr(r, WILD_DESCS), ptr(r, WILD_DESCS + 4),
                                            R + text(tw, enc, 'Disable visible wild Pokémon\nin grass, caves, and water.')))
    r.put(row + 8, struct.pack('<II', R + vals, R + descs), struct.pack('<II', R + WILD_VALS, R + WILD_DESCS))
    r.put(OPT_TABLE + 0x24 + OPT_WILD, b'\x03', b'\x02')

    # --- GetOption の 0x1F：0x21 なら 2、でなければ 0x4E1（ほかの id と同じく 0x8180234 の pop {r4}; pop {r1}; bx r1 で もどる）
    assert struct.unpack_from('<I', r.src, GETOPT_JT + 4 * OPT_WILD)[0] == R + 0x180282
    g = code(r, '''
        movs r0, #0x%X
        %s
        cmp r0, #0
        beq 1f
        movs r0, #2
        b 9f
    1:
        ldr r0, =0x%X
        %s
        subs r3, r0, #1
        sbcs r0, r3
    9:
        ldr r3, =0x08180235
    8:
        bx r3
        .ltorg
    ''' % (FLAG_OFF, _call(FLAG_GET), FLAG_MORE, _call(FLAG_GET)))
    r.put(GETOPT_JT + 4 * OPT_WILD, struct.pack('<I', R + g), struct.pack('<I', R + 0x180282))
    # --- SetOption の 0x1F（r5 ＝ 値。push {r4-r7,lr} のあと。0x818039C の pop で もどる）
    assert struct.unpack_from('<I', r.src, SETOPT_JT + 4 * OPT_WILD)[0] == R + 0x180392
    s = code(r, '''
        movs r0, #0x%X
        cmp r5, #2
        bne 1f
        %s
        ldr r0, =0x%X
        %s
        b 9f
    1:
        %s
        ldr r0, =0x%X
        cmp r5, #0
        beq 2f
        %s
        b 9f
    2:
        %s
    9:
        ldr r3, =0x0818039D
    8:
        bx r3
        .ltorg
    ''' % (FLAG_OFF, _call(FLAG_SET), FLAG_MORE, _call(FLAG_CLEAR), _call(FLAG_CLEAR), FLAG_MORE,
           _call(FLAG_SET), _call(FLAG_CLEAR)))
    r.put(SETOPT_JT + 4 * OPT_WILD, struct.pack('<I', R + s), struct.pack('<I', R + 0x180392))
    return 1


def patch_spawn(r):
    # --- 見える野生を出す所（0x82A4214）：0x82A437C の FlagGet(0)（いつも 0）の前に、オフなら けす所（0x82A4386：
    #   いま出ているものが あれば 0x82A4190(1, 0) で けして 0x0203CD22 を 0xFF に）へ。v1.0.5 の 0x81EFDAE と同じ
    f = code(r, '''
        movs r0, #0x%X
        %s
        cmp r0, #2
        beq 1f
        movs r0, #0
        %s
        cmp r0, #0
        bne 1f
        ldr r3, =0x082A444F
        bx r3
    1:
        ldr r3, =0x082A4387
    8:
        bx r3
        .ltorg
    ''' % (OPT_WILD, _call(GET_OPTION_PUB), _call(FLAG_GET)))
    jump(r, 0x2A437C, bytes.fromhex('002094f637ff0028'), f)
    # --- 出す数（0x82A3618）・間かく（0x82A3760）：「もっと」を !=0 でなく ==1 で見る（v1.0.5 の 0x82E61DE・0x82E6204・
    #   0x82E6352 と同じ。オフは ふつうと同じ）
    r.put(0x2A36D8, bytes.fromhex('012b2bd1'), bytes.fromhex('002b2bd0'))           # cmp r3,#1 ; bne
    r.put(0x2A36FE, bytes.fromhex('029b0526012b00d10826c046c046'),                  # r6 = (値 == 1) ? 8 : 5
          bytes.fromhex('029b5a1e93410326 5b421e400536'.replace(' ', '')))
    r.put(0x2A37B8, bytes.fromhex('01280dd0'), bytes.fromhex('00280dd1'))           # cmp r0,#1 ; beq
    return 1


def patch_random(r):
    # --- WildEncounterCheck（v1.0.5 の 0x82EF148 と同じ）：r0 ＝ encounterRate、もどりは あうかどうか
    wec = code(r, '''
        push {r4, r5, lr}
        lsls r4, r0, #4
        movs r0, #6
        %(avatar)s
        cmp r0, #0
        beq 1f
        movs r0, #80
        muls r0, r4
        movs r1, #100
        swi 6
        movs r4, r0
    1:
        ldr r0, =0x803
        %(flagget)s
        cmp r0, #0
        beq 2f
        lsrs r0, r4, #1
        adds r4, r4, r0
        b 3f
    2:
        ldr r0, =0x804
        %(flagget)s
        cmp r0, #0
        beq 3f
        lsrs r4, r4, #1
    3:
        ldr r0, =0x%(party)X
        movs r1, #0x13
        movs r2, #0
        %(getmon)s
        lsls r0, r0, #16
        lsrs r0, r0, #16
        movs r1, #0x30
        muls r0, r1
        ldr r3, =0x%(holdptr)X
        ldr r3, [r3]
        ldrb r0, [r3, r0]
        cmp r0, #0x1C
        bne 4f
        lsls r0, r4, #1
        movs r1, #3
        swi 6
        movs r4, r0
    4:
        ldr r0, =0x%(repel)X
        %(varget)s
        lsls r1, r0, #16
        bpl 5f
        lsls r1, r0, #17
        beq 5f
        lsls r4, r4, #1
    5:
        ldr r0, =0x%(party)X
        movs r1, #6
        movs r2, #0
        %(getmon)s
        cmp r0, #0
        bne 7f
        ldr r0, =0x%(party)X
        %(ability)s
        cmp r0, #0x23
        beq 20f
        cmp r0, #0x47
        beq 20f
        cmp r0, #0x63
        beq 20f
        cmp r0, #0x49
        beq 21f
        cmp r0, #0x5F
        beq 21f
        cmp r0, #0x97
        beq 21f
        cmp r0, #1
        beq 22f
        ldr r3, =0x%(sb1)X
        ldr r3, [r3]
        adds r3, #0x2E
        ldrb r3, [r3]
        cmp r0, #8
        bne 6f
        cmp r3, #8
        beq 21f
        b 7f
    6:
        cmp r0, #0x51
        bne 7f
        cmp r3, #4
        beq 21f
        b 7f
    20:
        lsls r4, r4, #1
        b 7f
    21:
        lsrs r4, r4, #1
        b 7f
    22:
        ldr r3, =0x%(hdr)X
        ldrh r3, [r3, #0x12]
        ldr r2, =0x169
        cmp r3, r2
        bne 21b
        lsls r3, r4, #1
        adds r4, r3, r4
        lsrs r4, r4, #2
    7:
        %(random)s
        ldr r1, =2880
        cmp r4, r1
        bhi 30f
        lsrs r0, r0, #16
        %(umod)s
        movs r3, #0
        cmp r0, r4
        bcs 31f
        movs r3, #1
    31:
        movs r0, r3
        b 32f
    30:
        movs r0, #1
    32:
        pop {r4, r5}
        pop {r1}
        bx r1
    8:
        bx r3
        .ltorg
    ''' % dict(avatar=_call(TEST_AVATAR), flagget=_call(FLAG_GET), getmon=_call(GET_MON_DATA), party=PARTY,
               holdptr=R + ITEM_HOLD_PTR, repel=REPEL_VAR, varget=_call(VAR_GET), ability=_call(GET_MON_ABILITY),
               sb1=SB1, hdr=MAP_HEADER, random=_call(RANDOM), umod=_call(UMOD)))

    # --- IsWildLevelAllowedByRepel（v1.0.5 の 0x82E542C と同じ）：r0 ＝ 野生の レベル
    repel = code(r, '''
        push {r4, r5, r6, r7, lr}
        movs r7, r0
        ldr r0, =0x%(repel)X
        %(varget)s
        lsls r0, r0, #16
        asrs r0, r0, #16
        cmp r0, #0
        bgt 1f
        movs r0, #1
        b 9f
    1:
        movs r5, #0
        ldr r6, =0x%(party)X
    2:
        movs r0, r6
        movs r1, #0x12
        movs r2, #0
        %(getmon)s
        cmp r0, #0
        beq 3f
        movs r0, r6
        movs r1, #0x36
        movs r2, #0
        %(getmon)s
        cmp r0, #0
        bne 3f
        movs r3, #0x54
        ldrb r3, [r6, r3]
        cmp r3, r5
        bls 3f
        movs r5, r3
    3:
        adds r6, #100
        ldr r3, =0x%(pend)X
        cmp r6, r3
        bne 2b
        subs r5, #1
        lsls r5, r5, #24
        lsrs r5, r5, #24
        movs r0, #0
        cmp r5, r7
        bcs 9f
        movs r0, #1
    9:
        pop {r4, r5, r6, r7}
        pop {r1}
        bx r1
    8:
        bx r3
        .ltorg
    ''' % dict(repel=REPEL_VAR, varget=_call(VAR_GET), party=PARTY, pend=PARTY + 600, getmon=_call(GET_MON_DATA)))

    # --- StandardWildEncounter(cur, prev)（v1.0.5 の 0x81ED91E〜 と同じ。バトルピラミッド・バトルパレスは ない）
    swe = code(r, '''
        push {r4, r5, r6, r7, lr}
        movs r6, r0
        movs r7, r1
        ldr r3, =0x%(hdr)X
        ldrh r3, [r3, #0x12]
        ldr r2, =0x32D
        cmp r3, r2
        bne 1f
        ldr r3, =0x%(avatar)X
        ldrb r3, [r3, #7]
        movs r2, #0x24
        muls r3, r2
        ldr r2, =0x%(objs)X
        adds r3, r3, r2
        ldrh r2, [r3, #0x10]
        subs r2, #0x28
        cmp r2, #0xD
        bhi 1f
        ldrh r2, [r3, #0x12]
        subs r2, #0x1D
        cmp r2, #8
        bls 90f
    1:
        %(getheader)s
        ldr r3, =0xFFFF
        cmp r0, r3
        beq 90f
        movs r5, r0
        lsls r0, r6, #24
        lsrs r0, r0, #24
        %(island)s
        cmp r0, #1
        bne 2f
        movs r4, #0
        b 10f
    2:
        lsls r0, r6, #24
        lsrs r0, r0, #24
        %(iswater)s
        cmp r0, #1
        beq 3f
        movs r0, #8
        %(avatar_f)s
        cmp r0, #0
        beq 90f
        lsls r0, r6, #24
        lsrs r0, r0, #24
        movs r1, r0
        subs r1, #0x70
        cmp r1, #3
        bls 3f
        subs r0, #0x7C
        cmp r0, #3
        bhi 90f
    3:
        movs r4, #1
    10:
        movs r0, r5
        movs r1, r4
        %(gettod)s
        movs r2, #24
        muls r0, r2
        movs r2, #100
        muls r2, r5
        adds r0, r0, r2
        ldr r3, =0x%(headers)X
        adds r3, r3, r0
        lsls r2, r4, #2
        adds r3, r3, r2
        ldr r5, [r3, #4]
        cmp r5, #0
        beq 90f
        cmp r6, r7
        beq 11f
        %(random)s
        lsrs r0, r0, #16
        movs r1, #100
        %(umod)s
        cmp r0, #59
        bhi 90f
    11:
        ldrb r0, [r5]
        %(wec)s
        cmp r0, #1
        bne 90f
        %(roamer)s
        cmp r0, #0
        beq 12f
        ldr r3, =0x%(ridx)X
        ldrb r3, [r3]
        movs r2, #0x1C
        muls r3, r2
        ldr r2, =0x%(sb1)X
        ldr r2, [r2]
        adds r3, r3, r2
        ldr r2, =0x31DC
        ldrb r0, [r3, r2]
        %(repel)s
        cmp r0, #0
        beq 90f
        %(startroamer)s
        b 91f
    12:
        cmp r4, #0
        bne 13f
        %(otest)s
        cmp r0, #1
        bne 13f
        movs r0, #3
        %(osetup)s
        cmp r0, #1
        beq 14f
    13:
        movs r0, r5
        movs r1, r4
        movs r2, #3
        %(trygen)s
        cmp r0, #1
        bne 90f
        cmp r4, #0
        beq 14f
        ldr r3, =0x%(surf)X
        strb r0, [r3]
    14:
        %(startwild)s
    91:
        movs r0, #1
        b 99f
    90:
        movs r0, #0
    99:
        pop {r4, r5, r6, r7}
        pop {r1}
        bx r1
    8:
        bx r3
        .ltorg
    ''' % dict(hdr=MAP_HEADER, avatar=AVATAR, objs=OBJ_EVENTS, getheader=_call(GET_HEADER_ID), island=_call(IS_LAND),
               iswater=_call(IS_WATER), avatar_f=_call(TEST_AVATAR), gettod=_call(GET_TOD), headers=WILD_HEADERS,
               random=_call(RANDOM), umod=_call(UMOD), wec=_call(wec), roamer=_call(TRY_ROAMER), ridx=ROAMER_IDX,
               sb1=SB1, repel=_call(repel), startroamer=_call(START_ROAMER), otest=_call(OUTBREAK_TEST),
               osetup=_call(OUTBREAK_SETUP), trygen=_call(TRY_GEN), surf=IS_SURFING_ENC, startwild=_call(START_WILD)))

    # --- CheckStandardWildEncounter(behavior)（v1.0.5 の 0x81EC92A・0x81ED3B8 と同じ。オフ と フラグ 0x4A9 を見る）
    cswe = code(r, '''
        push {r4, r5, r6, lr}
        movs r4, r0
        movs r0, #0x%(opt)X
        %(getopt)s
        cmp r0, #2
        bne 90f
        ldr r0, =0x%(noenc)X
        %(flagget)s
        cmp r0, #0
        bne 90f
        ldr r5, =0x%(state)X
        ldr r3, =0x%(sb1)X
        ldr r3, [r3]
        ldrh r3, [r3, #4]
        ldrh r2, [r5, #4]
        cmp r2, r3
        beq 1f
        strh r3, [r5, #4]
        movs r3, #0
        strb r3, [r5]
    1:
        ldrb r3, [r5]
        cmp r3, #3
        bhi 2f
        adds r3, #1
        strb r3, [r5]
        strh r4, [r5, #2]
        b 90f
    2:
        movs r0, r4
        ldrh r1, [r5, #2]
        %(swe)s
        strh r4, [r5, #2]
        cmp r0, #1
        bne 90f
        movs r3, #0
        strb r3, [r5]
        b 99f
    90:
        movs r0, #0
    99:
        pop {r4, r5, r6}
        pop {r1}
        bx r1
    8:
        bx r3
        .ltorg
    ''' % dict(opt=OPT_WILD, getopt=_call(GET_OPTION_PUB), noenc=FLAG_NO_ENC, flagget=_call(FLAG_GET), state=STATE,
               sb1=SB1, swe=_call(swe)))

    # --- ProcessPlayerFieldInput（0x8153F08）の 0x8153FA4：checkStandardWildEncounter のとき（そこの FlagGet(0) は
    #   WE_FLAG_NO_ENCOUNTER の のこり。何も見ていない）。r8 ＝ 足もとの metatileBehavior、r5 ＝ input
    f = code(r, '''
        mov r0, r8
        %s
        cmp r0, #1
        beq 1f
        ldrb r3, [r5]
        ldr r2, =0x08153FAD
        bx r2
    1:
        ldr r3, =0x0815405D
    8:
        bx r3
        .ltorg
    ''' % _call(cswe))
    jump(r, 0x153FA4, bytes.fromhex('0020e5f723f92b78'), f)
    return 1


def patch(r, enc, alloc_raw, tw):
    n0 = dict(v105_code.USED)
    n = patch_option(r, enc, alloc_raw, tw) + patch_spawn(r) + patch_random(r)
    print('  v105_wild: プログラム %d バイト、データ %d バイト' % (
        v105_code.USED['code'] - n0['code'], v105_code.USED['data'] - n0['data']))
    return n
