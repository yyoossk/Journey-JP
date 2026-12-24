"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_e）

  build.py から  kit_e.patch(r, enc, alloc_raw, tw)  で呼ぶ。場所は Journey v1.0.4（キットの FR Rev1 の番地は使わない）。
  書きかえる所は、どれも v1.0.4 の英語版（r.src）と いまの中身（r.d）を確かめてから書く。
  確かめの道具：tools_ja/testkit/kit_e/
  フラグ・変数は FRLG（pokeemerald-expansion の flags_frlg.h）と同じ番号。新しく使うものは、v1.0.4 の
  スクリプトを ぜんぶ たどって（script_guard の Walker）だれも さわっていない ことを 確かめた（testkit/kit_e/scan.py）。

  #45 セキエイこうげんの ショップで マスターボール（10000円）
      キット：シルフの 社長から マスターボールを もらったあと（FLAG_GOT_MASTER_BALL_FROM_SILPH）。
      Journey は シルフカンパニーに 入れない ので、チャンピオンに なったあと（FLAG_SYS_GAME_CLEAR 0x82C）か、
      社長から もらったあと（0x250。のちの 版で 入れるように なったとき）の どちらかで 売る。
      店の人（0x3C043C）の  pokemart 0x83C0454  を  call（新しい スクリプト）にして、条件が そろえば
      マスターボールを 先頭に 足した 品の表で pokemart。ねだんは 店の 値段・バッジの表（v105_data が のばした 表）の
      4 番（マスターボール）に 10000円・バッジ 0 を 入れる（道具の ねだん 0 は そのまま＝売れない）。

  #47 伝説の ポケモンが 殿堂入りで もどる（つかまえていない とき）
      Journey は「Win or run, you only get one shot」。殿堂入りの スクリプト（EventScript_SetDefeatedEliteFourFlagsVars
      0x3E7929）の  call 0x83E7950（ルギア・ホウオウ・デオキシスの「とびさった」を けす。FRLG の ResetLegendaries）を
      call（新しい スクリプト：もとの call ＋ callnative）にして、ずかんで つかまえていない 伝説・幻の
      「たたかった」「かくす」フラグを けす（キットの JpRespawnLegends と 同じ 作り）。
        フリーザー（0x82・0x2BE）サンダー（0x5D・0x2BF）ファイヤー（0x52・0x2BD）ミュウツー（0x81・0x2BC）
        ミュウ（Journey の サントアンヌごうの そと：0x850。0x851 ＝ トラックを うごかした は そのまま）
        ルギア（0x2F2・0x2F5）ホウオウ（0x2F3・0x2F6）デオキシス（0x2E4・0x2F7）
      つかまえたか は ずかんの「つかまえた」（SaveBlock1 + 0x360D、special 0x24C と 同じ）。

  #51 しんぴのチケット・オーロラチケット
      Journey の ROM には へそのいわ・たんじょうのしま の マップ・ホウオウ・ルギア・デオキシス の スクリプト、
      クチバの みなとの ふなのり（0x395762：FLAG_ENABLE_SHIP_NAVEL_ROCK 0x84A ＋ しんぴのチケット 0x2D9、
      FLAG_ENABLE_SHIP_BIRTH_ISLAND 0x84B ＋ オーロラチケット 0x2DA で 行き先が ふえる）が そのまま のこっている。
      しんぴのチケット（キットと 同じ）：タマムシマンション 3F の デザイナーに ずかんを 見せて しょうじょうの あと、
        全国ずかんなら もらえる（FLAG_RECEIVED_MYSTIC_TICKET 0x2A8・0x84A を 立てる）。しょうじょうの 画面からは
        マップを 読みなおして もどる ので、キットと 同じく VAR_TEMP_0（0x4000）＝ 2 を 目じるしに して、
        マップの ON_FRAME の スクリプト（3F の マップの スクリプトの 表を 新しく 置く）で わたす。
      オーロラチケット：キットでは バトルタワーで 28 れんしょうの あと エニシダが くれる。バトルタワーは kit_f が 入れる
        ので、ここでは わたす スクリプト（AURORA_GIVE）だけ 置いて r.kit_e['aurora_give'] に 入れる
        （kit_f の エニシダが  call する。FLAG_RECEIVED_AURORA_TICKET 0x2A7・0x84B を 立てる）。

  #52 殿堂入りの あと タマムシデパート 2F で わざマシンを 全部 売る
      Journey の わざマシンの 店の人（0x3B33F9）は「ぶつり／とくしゅ／へんか」を えらんで それぞれの 品の表で pokemart
      （0x3B344D・0x3B3457・0x3B3461）。殿堂入りの あと（0x82C）は、わざマシン 1〜226 を ぜんぶ わざの ぶんるいで 分けた
      表で 売る。ねだんは Journey の まま（店の 値段の表に あれば それ、なければ 道具の ねだん）。
      もっている わざマシンは 出ない（Journey の 店の きまり：0x822FA1C）のも そのまま。
"""
import os, struct

R = 0x08000000
EQ = 1

# ---- フラグ・変数（FRLG の 番号）
FLAG_SYS_GAME_CLEAR = 0x82C
FLAG_GOT_MASTER_BALL_FROM_SILPH = 0x250
FLAG_SYS_NATIONAL_DEX = 0x840
FLAG_RECEIVED_MYSTIC_TICKET = 0x2A8
FLAG_RECEIVED_AURORA_TICKET = 0x2A7
FLAG_ENABLE_SHIP_NAVEL_ROCK = 0x84A
FLAG_ENABLE_SHIP_BIRTH_ISLAND = 0x84B
VAR_TEMP_0 = 0x4000
VAR_RESULT = 0x800D
ITEM_MASTER_BALL = 4
ITEM_MYSTIC_TICKET = 0x2D9
ITEM_AURORA_TICKET = 0x2DA

# ---- 共通
SAVEBLOCK1_PTR = 0x030054DC
DEX_CAUGHT = 0x360D              # SaveBlock1 の つかまえた ポケモンの フラグ（special 0x24C 0x81DAA70 と 同じ）
FLAG_CLEAR = 0x08139194          # FlagClear(u16)
ITEM_SHOP_LIT = 0x22FA18         # 店の 値段・バッジの表 を 指す 定数（v105_data が のばした 表に 付けかえ済み）
ITEM_SHOP_V104 = 0xF99810
MART_TABLE = 0xF99788            # 店の 品の表（34）

# ---- #45
INDIGO_MART_AT = 0x3C0444        # pokemart 0x83C0454
INDIGO_ITEMS = 0x3C0454
MB_PRICE = 10000

# ---- #47
HOF_CALL_AT = 0x3E7944           # call 0x83E7950（ルギア・ホウオウ・デオキシスの とびさった を けす）
HOF_RESET = 0x3E7950
LEGENDS = [   # (全国ずかんの 番号, けす フラグ…)
    (144, 0x082, 0x2BE),         # フリーザー（ふたごじま B4F）
    (145, 0x05D, 0x2BF),         # サンダー（むじんはつでんしょ）
    (146, 0x052, 0x2BD),         # ファイヤー（ともしびやま）
    (150, 0x081, 0x2BC),         # ミュウツー（ハナダのどうくつ）
    (151, 0x850, 0),             # ミュウ（サントアンヌごうの そと、Journey が 足した もの）
    (249, 0x2F2, 0x2F5),         # ルギア（へそのいわ）
    (250, 0x2F3, 0x2F6),         # ホウオウ（へそのいわ）
    (386, 0x2E4, 0x2F7),         # デオキシス（たんじょうのしま）
]

# ---- #51
CONDO3F_HDR = 0x133B48C          # タマムシマンション 3F の マップの頭（+8 が マップの スクリプト 0x83B4E9B ＝ なし）
CONDO3F_SCRIPTS = 0x3B4E9B
DESIGNER_GOTO = 0x3B4F07         # goto 0x83B4F0D（ずかんを うめた → しょうじょう）
DIPLOMA = 0x3B4F0D               # message ; waitmessage ; delay 60 ; special 0x10A（ShowDiploma）; waitstate ; release ; end
JP = {
    'mystic_give': 'ずかんを うめてくれた おれいに\\nこれを あげよう！',
    'mystic_explain': 'それは しんぴの チケット！\\pクチバの みなとから ふねに のれば\\nさいはての ことうへ いけるんだ',
    'mystic_cant': 'じつは ずかんの おれいに\\nわたしたい ものが あるんだ\\pぜんこく ずかんに なったら\\nまた きてくれ！',
    'aurora_give': 'きみの うわさは\\nきいてるよ！\\pバトルタワーで 28にん\\nれんしょう したんだって？\\pすごいじゃないか！\\nこれを うけとって くれ！',
    'aurora_explain': 'その チケットを クチバこうの\\nふねのりに みせると いい\\pナナシマの 6のしまの みなみに\\nある ちいさな しまに\\lつれていって くれるよ\\pふしぎな いしが ある だけの\\nしまだけど\\pひとが いなくて しずかな\\nいい ところさ！',
    'aurora_gave': 'これからも きみの かつやくを\\nきたいして いるよ！',
}

# ---- #52
TM_CLERK = {    # pokemart の 場所 : (v1.0.4 の 品の表, わざの ぶんるい（gMovesInfo の +10 の bit5-6）)
    0x3B344D: (0x3B39F0, 1),     # ぶつり
    0x3B3457: (0x3B3A58, 2),     # とくしゅ
    0x3B3461: (0x3B3A9C, 3),     # へんか
}
TM_CLERK_NEXT = 0x83B346B        # pokemart の あとの goto
MOVES_INFO = 0x96F6C0            # gMovesInfo（0x40 バイトおき）
TMHM = 0x8C8210                  # gTMHMItemMoveIds（{道具, わざ} × 197。0 番は 空。v1.0.4 の 196 こ）
N_TM_OLD = 196
TM197_ITEM = 984                 # わざマシン197〜226 ＝ 道具 984〜1013（v105_save）
N_TM = 226


def _same(r, off, b, src=True):
    """r.d（と src=True なら 英語版 r.src も）が b か"""
    if src:
        assert bytes(r.src[off:off + len(b)]) == b, ('kit_e: 英語版と ちがう', hex(off), bytes(r.src[off:off + len(b)]).hex(), b.hex())
    assert bytes(r.d[off:off + len(b)]) == b, ('kit_e: いまの 中身が ちがう', hex(off), bytes(r.d[off:off + len(b)]).hex(), b.hex())


def u16(d, o):
    return struct.unpack_from('<H', d, o)[0]


def u32(d, o):
    return struct.unpack_from('<I', d, o)[0]


def P(o):
    return struct.pack('<I', R + o)


def H(v):
    return struct.pack('<H', v)


def _refs(d, target):
    p = struct.pack('<I', R + target)
    out, j = [], d.find(p)
    while j >= 0:
        out.append(j)
        j = d.find(p, j + 1)
    return out


# スクリプトの 命令（expansion の 番号）
def setflag(f): return b'\x29' + H(f)
def checkflag(f): return b'\x2b' + H(f)
def setvar(v, x): return b'\x16' + H(v) + H(x)
def compare(v, x): return b'\x21' + H(v) + H(x)
def goto(o): return b'\x05' + P(o)
def call(o): return b'\x04' + P(o)
def goto_if(c, o): return b'\x06' + bytes([c]) + P(o)
def pokemart(o): return b'\x86' + P(o)
def checkitem(i, n): return b'\x47' + H(i) + H(n)
def callnative(fn): return b'\x23' + struct.pack('<I', R + fn + 1)
def msgbox(t): return b'\x0f\x00' + P(t) + b'\x09\x04'          # loadword 0, 文 ; callstd MSGBOX_DEFAULT
def giveitem(i, n=1): return b'\x1a' + H(0x8000) + H(i) + b'\x1a' + H(0x8001) + H(n) + b'\x09\x00'   # callstd STD_OBTAIN_ITEM
lock, faceplayer, release, lockall, releaseall, end, ret = b'\x6a', b'\x5a', b'\x6c', b'\x69', b'\x6b', b'\x02', b'\x03'


def _script(alloc_raw, tw, r, build):
    """build(base) → bytes。大きさを はかってから 置く"""
    size = len(build(0x1000000))
    o = alloc_raw(tw, b'\x00' * size)
    b = build(o)
    assert len(b) == size
    r.put(o, b)
    return o


def _items(d, o):
    out = []
    while u16(d, o):
        out.append(u16(d, o))
        o += 2
    return out


def _u16list(xs):
    return b''.join(H(x) for x in xs) + b'\x00\x00'


# ================================================================ #45 マスターボール
def master_ball(r, enc, alloc_raw, tw):
    # 店の人：lock ; faceplayer ; message ; waitmessage ; pokemart 品の表 ; loadword「またどうぞ」…
    head = lambda lst: b'\x6a\x5a\x67' + P(0x3EA961) + b'\x66' + pokemart(lst) + b'\x0f\x00' + P(0x3EA97F)
    assert bytes(r.src[0x3C043C:0x3C043C + 19]) == head(INDIGO_ITEMS)
    # 品の表は v105_data が スプレーを 足して 付けかえ済み。ここと 店の表（12 番）だけが 指す
    cur = u32(r.d, INDIGO_MART_AT + 1) - R
    assert bytes(r.d[0x3C043C:0x3C043C + 19]) == head(cur)
    assert r.d[INDIGO_MART_AT] == 0x86 and _refs(r.src, INDIGO_ITEMS) == [INDIGO_MART_AT + 1, MART_TABLE + 4 * 12]
    assert _refs(r.d, cur) == [INDIGO_MART_AT + 1, MART_TABLE + 4 * 12], [hex(x) for x in _refs(r.d, cur)]
    items = _items(r.d, cur)
    assert set(items) >= set(_items(r.src, INDIGO_ITEMS)) and ITEM_MASTER_BALL not in items, items
    mb_items = alloc_raw(tw, _u16list([ITEM_MASTER_BALL] + items))

    def build(b):
        mb = b + 2 * (3 + 6) + 5 + 1           # checkflag・goto_if を 2 つ、pokemart ; return の あと
        s = checkflag(FLAG_SYS_GAME_CLEAR) + goto_if(EQ, mb)
        s += checkflag(FLAG_GOT_MASTER_BALL_FROM_SILPH) + goto_if(EQ, mb)
        s += pokemart(cur) + ret
        return s + pokemart(mb_items) + ret
    s = _script(alloc_raw, tw, r, build)
    r.put(INDIGO_MART_AT, call(s), pokemart(cur))
    # ねだん：店の 値段・バッジの表（u32 値段、u8 バッジ、u8 1＝この値段を使う、u16 0）の 4 番
    tab = u32(r.d, ITEM_SHOP_LIT) - R
    assert u32(r.src, ITEM_SHOP_LIT) == R + ITEM_SHOP_V104
    e = tab + 8 * ITEM_MASTER_BALL
    _same(r, ITEM_SHOP_V104 + 8 * ITEM_MASTER_BALL, b'\x00' * 8)
    assert bytes(r.d[e:e + 8]) == b'\x00' * 8, bytes(r.d[e:e + 8]).hex()
    r.put(e, struct.pack('<IBBH', MB_PRICE, 0, 1, 0), b'\x00' * 8)
    return 3


# ================================================================ #47 伝説が 殿堂入りで もどる
def legends(r, enc, alloc_raw, tw):
    # EventScript_SetDefeatedEliteFourFlagsVars の 終わり：call 0x83E7950 ; return、0x83E7950 は 3 つの clearflag ; return
    _same(r, HOF_CALL_AT, call(HOF_RESET) + ret)
    _same(r, HOF_RESET, b'\x2a' + H(0x2F5) + b'\x2a' + H(0x2F6) + b'\x2a' + H(0x2F7) + ret)
    # けす フラグは、それぞれの 伝説の スクリプトが 使っている ものか（setflag／checkflag）
    for dex, *fl in LEGENDS:
        for f in fl:
            if f:
                assert r.src.find(b'\x2b' + H(f)) >= 0 or r.src.find(b'\x29' + H(f)) >= 0, hex(f)
    # FlagClear と SaveBlock1 の つかまえた フラグ（0x81DAA70 の 定数）
    _same(r, FLAG_CLEAR - R, bytes.fromhex('000410b5030c'))      # lsls r0,r0,#16 ; push {r4,lr} ; lsrs r3,r0,#16
    _same(r, 0x1DAAD4, struct.pack('<I', SAVEBLOCK1_PTR))
    _same(r, 0x1DAADC, struct.pack('<I', DEX_CAUGHT))
    tab = b''.join(struct.pack('<HHH', dex, f1, f2) for dex, f1, f2 in LEGENDS) + b'\x00\x00'
    tab_at = alloc_raw(tw, tab)
    fn = r.add_code('''
        push {r4, r5, lr}
        ldr r4, =0x%X
1:
        ldrh r0, [r4]
        cmp r0, #0
        beq 9f
        subs r0, #1
        lsrs r1, r0, #3
        movs r2, #7
        ands r2, r0
        ldr r3, =0x%X
        ldr r3, [r3]
        ldr r5, =0x%X
        adds r3, r3, r5
        ldrb r3, [r3, r1]
        lsrs r3, r3, r2
        movs r5, #1
        tst r3, r5
        bne 2f
        ldrh r0, [r4, #2]
        bl 8f
        ldrh r0, [r4, #4]
        bl 8f
2:
        adds r4, #6
        b 1b
9:
        pop {r4, r5}
        pop {r0}
        bx r0
8:
        ldr r3, =0x%X
        bx r3
        .ltorg
''' % (R + tab_at, SAVEBLOCK1_PTR, DEX_CAUGHT, FLAG_CLEAR + 1))
    s = alloc_raw(tw, call(HOF_RESET) + callnative(fn) + ret)
    r.put(HOF_CALL_AT, call(s), call(HOF_RESET))
    return 1


# ================================================================ #51 しんぴのチケット・オーロラチケット
def tickets(r, enc, alloc_raw, tw):
    t = {k: tw.alloc(enc(v)) for k, v in JP.items()}
    # --- しんぴのチケット：タマムシマンション 3F の デザイナー
    _same(r, DESIGNER_GOTO, goto(DIPLOMA))
    _same(r, DIPLOMA, b'\x67' + P(0x3B504E) + b'\x66' + b'\x28' + H(0x3C) + b'\x25' + H(0x10A) + b'\x27\x6c\x02')
    # 3F の マップの スクリプトは なし（0 の 1 バイト）。ほかの マップからは 指されていない
    _same(r, CONDO3F_HDR + 8, P(CONDO3F_SCRIPTS))
    _same(r, CONDO3F_SCRIPTS, b'\x00')
    assert _refs(r.src, CONDO3F_SCRIPTS) == [CONDO3F_HDR + 8]

    def after(b):
        L = {}
        def body(L):
            x = setvar(VAR_TEMP_0, 0) + lockall
            x += checkflag(FLAG_RECEIVED_MYSTIC_TICKET) + goto_if(EQ, L.get('end', 0))
            x += checkitem(ITEM_MYSTIC_TICKET, 1) + compare(VAR_RESULT, 1) + goto_if(EQ, L.get('end', 0))
            x += checkflag(FLAG_SYS_NATIONAL_DEX) + goto_if(0, L.get('cant', 0))
            x += msgbox(t['mystic_give']) + giveitem(ITEM_MYSTIC_TICKET)
            x += compare(VAR_RESULT, 0) + goto_if(EQ, L.get('end', 0))
            x += setflag(FLAG_RECEIVED_MYSTIC_TICKET) + setflag(FLAG_ENABLE_SHIP_NAVEL_ROCK)
            x += msgbox(t['mystic_explain'])
            L['end'] = b + len(x)
            x += releaseall + end
            L['cant'] = b + len(x)
            x += msgbox(t['mystic_cant']) + releaseall + end
            return x
        body(L)
        return body(L)
    after_at = _script(alloc_raw, tw, r, after)
    # ON_FRAME の 表：VAR_TEMP_0 ＝ 2 なら after（変数 0 で おわり）
    frame = alloc_raw(tw, H(VAR_TEMP_0) + H(2) + P(after_at) + H(0))
    ms = alloc_raw(tw, b'\x02' + P(frame) + b'\x00')
    r.put(CONDO3F_HDR + 8, P(ms), P(CONDO3F_SCRIPTS))
    # しょうじょうの 前に VAR_TEMP_0 ＝ 2
    pre = alloc_raw(tw, setvar(VAR_TEMP_0, 2) + goto(DIPLOMA))
    r.put(DESIGNER_GOTO, goto(pre), goto(DIPLOMA))

    # --- オーロラチケット：わたす スクリプト（kit_f の エニシダが call する。lock・faceplayer は 呼ぶ 側）
    def aurora(b):
        L = {}
        def body(L):
            x = checkitem(ITEM_AURORA_TICKET, 1) + compare(VAR_RESULT, 1) + goto_if(EQ, L.get('gave', 0))
            x += msgbox(t['aurora_give']) + giveitem(ITEM_AURORA_TICKET)
            x += compare(VAR_RESULT, 0) + goto_if(EQ, L.get('ret', 0))
            x += setflag(FLAG_RECEIVED_AURORA_TICKET) + setflag(FLAG_ENABLE_SHIP_BIRTH_ISLAND)
            x += msgbox(t['aurora_explain'])
            L['ret'] = b + len(x)
            x += ret
            L['gave'] = b + len(x)
            x += msgbox(t['aurora_gave']) + ret
            return x
        body(L)
        return body(L)
    aurora_at = _script(alloc_raw, tw, r, aurora)
    if not hasattr(r, 'kit_e'):
        r.kit_e = {}
    r.kit_e['aurora_give'] = aurora_at
    return 3


# ================================================================ #52 殿堂入りの あと わざマシン 全部
def all_tms(r, enc, alloc_raw, tw):
    import v105_save
    d5 = open(v105_save.V105, 'rb').read()
    tms = []                                     # (わざマシンの 番号, 道具, わざ)
    for k in range(1, N_TM_OLD + 1):
        it, mv = struct.unpack_from('<HH', r.src, TMHM + 4 * k)
        tms.append((k, it, mv))
    for k in range(N_TM_OLD + 1, N_TM + 1):     # v1.0.5 の 表（v105_save と 同じ もの）
        it, mv = struct.unpack_from('<HH', d5, v105_save.TMHM_V105 + 4 * k)
        assert it == TM197_ITEM + k - N_TM_OLD - 1, (k, it)
        tms.append((k, it, mv))
    for k in range(1, N_TM_OLD + 1):             # v1.0.5 も 1〜196 は 同じ
        assert struct.unpack_from('<HH', d5, v105_save.TMHM_V105 + 4 * k) == tms[k - 1][1:], k
    assert len({it for _, it, _ in tms}) == N_TM
    cat = lambda mv: (u16(r.src, MOVES_INFO + 0x40 * mv + 10) >> 5) & 3
    lists = {1: [], 2: [], 3: []}
    for k, it, mv in tms:
        lists[cat(mv)].append(it)
    assert sum(map(len, lists.values())) == N_TM
    n = 0
    for at, (old, c) in TM_CLERK.items():
        # v1.0.4：pokemart 品の表 ; goto 0x83B346B。v105_data が 品の表を のばして 付けかえ済み
        assert bytes(r.src[at:at + 10]) == pokemart(old) + goto(TM_CLERK_NEXT - R)
        cur = u32(r.d, at + 1) - R
        assert _refs(r.d, cur) == [at + 1, MART_TABLE + 4 * [u32(r.src, MART_TABLE + 4 * k) - R for k in range(34)].index(old)]
        _same(r, at + 5, goto(TM_CLERK_NEXT - R))
        assert r.d[at] == 0x86
        assert set(_items(r.d, cur)) >= set(_items(r.src, old))
        # いまの 表の わざマシンが みな その ぶんるい か（わざの ぶんるいの 読み方の 確かめ）
        for it in _items(r.d, cur):
            assert it in lists[c], (hex(at), it, c)
        full = alloc_raw(tw, _u16list(lists[c]))

        def build(b, cur=cur, full=full):
            s = checkflag(FLAG_SYS_GAME_CLEAR) + goto_if(EQ, b + 3 + 6 + 5 + 1) + pokemart(cur) + ret
            return s + pokemart(full) + ret
        s = _script(alloc_raw, tw, r, build)
        r.put(at, call(s), pokemart(cur))
        n += 1
    return n


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += master_ball(r, enc, alloc_raw, tw)
    n += legends(r, enc, alloc_raw, tw)
    n += tickets(r, enc, alloc_raw, tw)
    n += all_tms(r, enc, alloc_raw, tw)
    return n
