"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_c）

  build.py から  kit_c.patch(r, enc, alloc_raw, tw)  で呼ぶ（kit_b の あと）。
  キット（yyoossk/FireRed-Gunk-JP v1.12.2）の 番地は 日本版ファイアレッドの もので Journey には あてはまらないので、
  同じ ふるまいを Journey（v1.0.4 ＋ v1.0.5 の機能）の プログラムに 作りなおして 入れる。
  書きかえる所は、どれも いまの 中身（r.d。ほかの 部分が 先に 書きかえた所は その あとの 中身）を 確かめてから 書く。

  入れる もの（kit/gunk_v1.12.2/kit_features.md の 番号）
    #43 ゲーム中の「せってい」の「ニックネーム」（しない なら つかまえた あと 聞かない）
    #20 むげんスプレー（だいじなもの。むしよけを 入れたり 切ったり）
    #12 ランニングシューズを はやく（自転車と 同じ 1 マス 6 フレーム）。家・建物の 中で 走れるのは Journey に もう ある

  使う 入れ物（JRN の 入れ物 [0x03000AD8] ＋0x63A の ビット。bit0 は v105_code の しんかのきせき、bit1 は v105_ui の
  さかさしんか）
    bit5  ニックネーム「しない」（1 なら つかまえた あと 聞かない）
    bit6  むげんスプレー オン
  どちらも 新しい ゲームで 0x194094 の フック（v105_code）が 0x63A を 書きなおすので 0 から はじまる。
  ニックネームは ゲーム中の せっていなので、ほかの せっていと 同じく NewGameInitData（0x1C0318）が 前の 値に もどす。
"""
import struct

R = 0x08000000
JRN = 0x03000AD8
JRN_OFS = 0x63A
BIT_NICK = 5
BIT_REPEL = 6

# 関数（v1.0.4）
VAR_GET = 0x138F94
VAR_SET = 0x139028
PLAY_SE = 0x237D2C
MUST_NICKNAME = 0x194844          # ナズロックの「かならず つける」の とき 0 でない（Cmd_trygivecaughtmonnick が「いいえ」を こばむ）
DISPLAY_ITEM_MSG_BAG = 0x1AEC10   # (taskId, 文, もどり) …がくしゅうそうち（0x18D760）と 同じ 呼び方
DISPLAY_ITEM_MSG_FIELD = 0x24AAC4 # (taskId, 1, 文, もどり)
ITEM_MSG_CB_BAG = 0x0818CD3D
ITEM_MSG_CB_FIELD = 0x08249DC1
G_TASKS = 0x03006F78
G_BATTLESCRIPT_CURR_INSTR = 0x02002948

USED = {'code': 0, 'data': 0}


def code(r, src):
    from asm import assemble
    USED['code'] += len(assemble(src, 0x1FF0400))
    return r.add_code(src)


def data(alloc_raw, tw, b):
    USED['data'] += len(b)
    return alloc_raw(tw, b)


def text(tw, enc, s):
    b = enc(s)
    USED['data'] += len(b) + 1
    return tw.alloc(b)


def jump(r, off, expect, target, reg='r3'):
    """off（4 の倍数）の 8 バイト（expect）を「ldr reg,[pc,#0]; bx reg; .word target」にする"""
    assert off % 4 == 0 and len(expect) == 8
    rn = int(reg[1:])
    r.put(off, struct.pack('<HHI', 0x4800 | (rn << 8), 0x4700 | (rn << 3), R + target + 1), expect)


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def jrn_bit(bit, lbl=97):
    """r0 ＝ JRN+0x63A の bit（入れ物が ない・しるしが ちがえば 0）。r1〜r3 を こわす"""
    return '''
        ldr r3, =0x%X
        ldr r3, [r3]
        movs r0, #0
        cmp r3, #0
        beq %df
        ldr r1, [r3, #4]
        ldr r2, =0x314E524A
        cmp r1, r2
        bne %df
        ldr r1, =0x634
        ldr r1, [r3, r1]
        ldr r2, =0x3258524A
        cmp r1, r2
        bne %df
        ldr r1, =0x%X
        ldrb r0, [r3, r1]
        lsrs r0, r0, #%d
        movs r1, #1
        ands r0, r1
    %d:
    ''' % (JRN, lbl, lbl, lbl, JRN_OFS, bit, lbl)


def jrn_ptr(reg='r0', lbl=96):
    """reg ＝ &JRN[0x63A]（入れ物が ない・しるしが ちがえば 0）。r1〜r3（reg 以外）を こわす"""
    return '''
        ldr r3, =0x%X
        ldr r3, [r3]
        movs %s, #0
        cmp r3, #0
        beq %df
        ldr r1, [r3, #4]
        ldr r2, =0x314E524A
        cmp r1, r2
        bne %df
        ldr r1, =0x634
        ldr r1, [r3, r1]
        ldr r2, =0x3258524A
        cmp r1, r2
        bne %df
        ldr r1, =0x%X
        adds %s, r3, r1
    %d:
    ''' % (JRN, reg, lbl, lbl, lbl, JRN_OFS, reg, lbl)


# ================================================================== #43 ニックネーム
INGAME_PAGES = 0x983F34           # ゲーム中の せってい：ページの表（12 バイト × 3）、項目 16 バイト {id, 名前, 値の名前, 説明}
OPT_TABLE = 0x7ACF38              # はじめの値 0x24 こ、数 0x24 こ
GETOPT_JT, SETOPT_JT = 0x7ACDF8, 0x7ACE98
OPT_NICK = 0x13                   # どこからも 使われていない id（GetOption／SetOption は ふつうの 入れ物 0x8180200・0x81803A2 に
                                  # ゆく だけで、ほかに 読む所が ない。はじめの値は 1 だったのを 0 に）
OPT_FRAME = 0x0C                  # 「わくの いろ」（この 前に 入れる）
BS_TRY_NICK = 0x2E9863            # BattleScript_TryNicknameCaughtMon：printstring 0xF2; waitstate; setbyte gBattleCommunication,0;
                                  # trygivecaughtmonnick; givecaughtmon …
BS_GIVE_CAUGHT = 0x2E986E         # givecaughtmon（てもちが いっぱいなら ボックスへ・その 文も ここから）


def patch_nick(r, enc, alloc_raw, tw):
    # --- せっていの 項目：1 ページめ（せってい）の「わくの いろ」の 前に「ニックネーム」（する・しない）
    ent = u32(r.d, INGAME_PAGES + 4) - R
    n = u32(r.d, INGAME_PAGES + 8)
    rows = [bytes(r.d[ent + 16 * i:ent + 16 * i + 16]) for i in range(n)]
    ids = [u32(x, 0) for x in rows]
    assert OPT_NICK not in ids and ids[-1] == OPT_FRAME, ids
    for p in range(3):
        pe, pn = u32(r.d, INGAME_PAGES + 12 * p + 4) - R, u32(r.d, INGAME_PAGES + 12 * p + 8)
        assert all(u32(r.d, pe + 16 * i) != OPT_NICK for i in range(pn))
    name = text(tw, enc, 'ニックネーム')
    vals = data(alloc_raw, tw, struct.pack('<2I', R + text(tw, enc, 'する'), R + text(tw, enc, 'しない')))
    descs = data(alloc_raw, tw, struct.pack('<2I', *[R + text(tw, enc, s) for s in (
        'つかまえた あとに\\nニックネームを つけるか きく',
        'つかまえた あとに きかない\\nかならず つける ルールでは きく')]))
    rows.insert(len(rows) - 1, struct.pack('<IIII', OPT_NICK, R + name, R + vals, R + descs))
    t = data(alloc_raw, tw, b''.join(rows))
    r.put(INGAME_PAGES + 4, struct.pack('<I', R + t), struct.pack('<I', R + ent))
    r.put(INGAME_PAGES + 8, struct.pack('<I', n + 1), struct.pack('<I', n))
    # 数の表：はじめの値 0（する）・数 2
    r.put(OPT_TABLE + OPT_NICK, b'\x00', b'\x01')
    r.put(OPT_TABLE + 0x24 + OPT_NICK, b'\x02', b'\x02')

    # --- GetOption の 0x13：JRN+0x63A の bit5（0x8180234 の pop {r4}; pop {r1}; bx r1 で もどる）
    g = code(r, jrn_bit(BIT_NICK) + '''
        ldr r3, =0x08180235
        bx r3
        .ltorg
    ''')
    r.put(GETOPT_JT + 4 * OPT_NICK, struct.pack('<I', R + g), struct.pack('<I', R + 0x180200))
    # --- SetOption の 0x13（r5 ＝ 値。push {r4-r7,lr} のあと。0x818039C の pop で もどる）
    s = code(r, jrn_ptr('r0') + '''
        cmp r0, #0
        beq 9f
        ldrb r1, [r0]
        movs r2, #%d
        bics r1, r2
        cmp r5, #0
        beq 1f
        orrs r1, r2
    1:
        strb r1, [r0]
    9:
        ldr r3, =0x0818039D
        bx r3
        .ltorg
    ''' % (1 << BIT_NICK))
    r.put(SETOPT_JT + 4 * OPT_NICK, struct.pack('<I', R + s), struct.pack('<I', R + 0x1803A2))

    # --- つかまえた あと：「ニックネームを つけますか？」の 前で、せっていが「しない」で「かならず つける」で ないなら
    #   givecaughtmon へ とぶ（てもちが いっぱいなら そのまま ボックスへ送られ、「ボックスに おくられた」が出る）
    nat = code(r, '''
        push {r4, lr}
        ldr r3, =0x%X
        bl 8f
        cmp r0, #0
        bne 1f
    ''' % (R + MUST_NICKNAME + 1) + jrn_bit(BIT_NICK) + '''
        cmp r0, #0
        beq 1f
        ldr r1, =0x%X
        ldr r0, =0x%X
        str r0, [r1]
        b 9f
    1:
        ldr r1, =0x%X
        ldr r0, [r1]
        adds r0, #5
        str r0, [r1]
    9:
        pop {r4}
        pop {r0}
        bx r0
    8:
        bx r3
        .ltorg
    ''' % (G_BATTLESCRIPT_CURR_INSTR, R + BS_GIVE_CAUGHT, G_BATTLESCRIPT_CURR_INSTR))
    orig = bytes(r.d[BS_TRY_NICK:BS_TRY_NICK + 11])
    assert orig == bytes.fromhex('0cf20031255429000200bf'), orig.hex()
    bs = data(alloc_raw, tw, b'\xfa' + struct.pack('<I', R + nat + 1) + orig[:10] +
              b'\x1f' + struct.pack('<I', R + BS_TRY_NICK + 10))
    r.put(BS_TRY_NICK, b'\x1f' + struct.pack('<I', R + bs), orig[:5])
    return 1


# ================================================================== #20 むげんスプレー
ITEMS_V104 = 0x8C8524             # もとの gItemsInfo（v105_save が のばして うつした。表を 指す 定数から いまの 場所を 読む）
ITEM_E = 0x30
ITEM_ENDLESS = 1014               # のばした 表の あき（0 番の 写し）。v105_save の N_ITEMS_TABLE（1016）より 小さい
ITEM_REPEL, ITEM_MAX_REPEL = 114, 116
ITEM_EXP_SHARE = 461              # がくしゅうそうち（同じ 切りかえの だいじなもの）
IS_WILD_ALLOWED_BY_REPEL = 0x2A237C
OWE_DESPAWN_BY_REPEL = 0x2A4070   # 見える 野生を むしよけで けすか（ポケモンの 入れ物ごと）
UPDATE_REPEL_SCRIPT_LIT = 0x2A2378   # UpdateRepelCounter の ScriptContext_SetupScript(EventScript_SprayWoreOff)
SPRAY_WORE_OFF = 0x0841AF3D
BUFFER_SPRAY_NAME = 0x0841AF1F    # EventScript_BufferSprayName（EventScript_SprayWoreOff の はじめの lock; call の 先）
NG_DEX_GET = 0x3A84C0             # 新しい ゲームの はじめ（研究所の ON_FRAME 0x40F9==4 → 0x83A84B7）で オーキドが
                                  # ずかんと モンスターボールを くれる 所の setflag FLAG_SYS_POKEDEX_GET ; special 0x1EE
ADD_BAG_ITEM = 0x18AE5C            # AddBagItem(どうぐ, かず)
MOM_LOOKING_GREAT = 0x3A6B94      # 1かいの ママ：かいふくの あとの「よかった！ あなたも…」（msgbox）
FLAG_SYS_POKEDEX_GET = 0x829
OAK_TEXT, MOM_TEXT = 0x083A9247, 0x083A6D2E   # 名前の窓に「オーキド」「ママ」が 出る 文（話し手の 表で 名前を 写す。OAK_TEXT は kit_f が 使う）
SPEAKER_LIT = 0x15D8F8            # 話し手の 表（文・名前・番号 の 12 バイト）の 場所と 数（0x815D898 が 前から さがす）
# 道具の 番号の 確かめ「番号 - 1 <= 1012」（v105_save が 982 → 1012 に した）を 1013 に（1014 まで）。
# 道具の ランダマイザー（0x20F510・0x20F514）は 1013 まで の まま（むげんスプレーを えらばない）
ITEM_MAX_CHECKS = (0x18BA00, 0x18C8F8, 0x18C9A4, 0x18CA60, 0x18CC84, 0x19020C, 0x197E30, 0x223430, 0x22FAA4)
SE_REPEL, SE_PC_OFF = 0x2F, 0x03


def items_table(r):
    o = next(i for i in range(0, 0x2E0000, 4) if u32(r.src, i) == R + ITEMS_V104)
    return u32(r.d, o) - R


def endless_check(lbl=97):
    return jrn_bit(BIT_REPEL, lbl)


def patch_repel(r, enc, alloc_raw, tw):
    T = items_table(r)
    e0 = bytes(r.d[T:T + ITEM_E])
    slot = T + ITEM_E * ITEM_ENDLESS
    assert bytes(r.d[slot:slot + ITEM_E]) == e0, 'どうぐ %d が あいていない' % ITEM_ENDLESS
    nm = text(tw, enc, 'むげんスプレー')
    t_on = text(tw, enc, 'むげんスプレーを オンにした\\nよわい ポケモンが でなくなる{FC 09}')
    t_off = text(tw, enc, 'むげんスプレーを オフにした{FC 09}')
    # バッグの 説明は はばに あわせて 折りかえして 2 行（1 行 15 字くらい）
    de = text(tw, enc, 'なんども つかえる むしよけ\\nつかうと オンオフが かわる')

    # --- バッグ・SELECT から つかう：オン／オフを 切りかえて 文（がくしゅうそうち 0x18D760 と 同じ 出し方）
    use = code(r, '''
        push {r4, r5, r6, lr}
        lsls r4, r0, #24
        lsrs r4, r4, #24
    ''' + jrn_ptr('r0') + '''
        movs r6, #0
        cmp r0, #0
        beq 1f
        ldrb r1, [r0]
        movs r2, #%d
        eors r1, r2
        strb r1, [r0]
        ands r1, r2
        beq 1f
        movs r6, #1
    1:
        movs r0, #%d
        cmp r6, #0
        beq 2f
        movs r0, #%d
    2:
        ldr r3, =0x%X
        bl 8f
        ldr r5, =0x%X
        cmp r6, #0
        beq 3f
        ldr r5, =0x%X
    3:
        lsls r2, r4, #2
        adds r2, r2, r4
        lsls r2, r2, #3
        ldr r3, =0x%X
        adds r3, r3, r2
        movs r2, #0xC
        ldrsh r3, [r3, r2]
        cmp r3, #0
        bne 4f
        movs r0, r4
        movs r1, r5
        ldr r2, =0x%X
        ldr r3, =0x%X
        bl 8f
        b 9f
    4:
        movs r0, r4
        movs r1, #1
        movs r2, r5
        ldr r3, =0x%X
        ldr r6, =0x%X
        bl 7f
    9:
        pop {r4, r5, r6}
        pop {r0}
        bx r0
    7:
        bx r6
    8:
        bx r3
        .ltorg
    ''' % (1 << BIT_REPEL, SE_PC_OFF, SE_REPEL, R + PLAY_SE + 1, R + t_off, R + t_on, G_TASKS,
           ITEM_MSG_CB_BAG, R + DISPLAY_ITEM_MSG_BAG + 1, ITEM_MSG_CB_FIELD, R + DISPLAY_ITEM_MSG_FIELD + 1))

    # --- どうぐの 表：1014 番に だいじなもの（がくしゅうそうちと 同じ ポケット・使い方の 種類）
    ex = bytes(r.d[T + ITEM_E * ITEM_EXP_SHARE:T + ITEM_E * (ITEM_EXP_SHARE + 1)])
    rp = bytes(r.d[T + ITEM_E * ITEM_REPEL:T + ITEM_E * (ITEM_REPEL + 1)])
    mx = bytes(r.d[T + ITEM_E * ITEM_MAX_REPEL:T + ITEM_E * (ITEM_MAX_REPEL + 1)])
    assert ex[0x1E] == 0x21 and ex[0x20] == 2, ex.hex()        # だいじなもの・フィールドで つかう
    e = bytearray(ITEM_E)
    struct.pack_into('<IHxxIIIII', e, 0, 0, 0, R + use + 1, R + de, 0, R + nm, R + nm)
    e[0x1C:0x24] = bytes([0, 0, ex[0x1E], 0, ex[0x20], 0, 0, 0])
    struct.pack_into('<III', e, 0x24, u32(rp, 0x24), u32(mx, 0x28), 0)   # むしよけスプレーの 絵 ＋ ゴールドスプレーの 色（キットと 同じ）
    r.put(slot, bytes(e), e0)

    # --- IsWildLevelAllowedByRepel（0x82A237C）：むげんスプレーが オンなら むしよけが きいている ときと 同じに
    #   （さきの 0x82A2398 から：てもちの 先頭の ポケモンの レベルより 低い 野生は 出さない）
    f = code(r, '''
        push {r4, r5, r6, r7, lr}
        lsls r6, r0, #24
    ''' + endless_check() + '''
        cmp r0, #0
        beq 1f
        lsrs r6, r6, #24
        ldr r3, =0x082A2399
        bx r3
    1:
        ldr r0, =0x4021
        ldr r3, =0x%X
        bl 8f
        ldr r3, =0x082A2387
        bx r3
    8:
        bx r3
        .ltorg
    ''' % (R + VAR_GET + 1))
    assert bytes(r.d[IS_WILD_ALLOWED_BY_REPEL:IS_WILD_ALLOWED_BY_REPEL + 12]) == bytes.fromhex('f0b506061b4896f607fe0004')
    jump(r, IS_WILD_ALLOWED_BY_REPEL, bytes.fromhex('f0b506061b4896f6'), f)
    # --- 見える 野生：むしよけが きいていれば 低い レベルの ものを けす（0x82A4070）。オンでも 同じに
    f = code(r, endless_check() + '''
        cmp r0, #0
        beq 1f
        ldr r3, =0x082A408B
        bx r3
    1:
        ldr r0, =0x4021
        ldr r3, =0x%X
        bl 8f
        lsls r0, r0, #16
        ldr r3, =0x082A407D
        bx r3
    8:
        bx r3
        .ltorg
    ''' % (R + VAR_GET + 1))
    assert bytes(r.d[OWE_DESPAWN_BY_REPEL:OWE_DESPAWN_BY_REPEL + 12]) == bytes.fromhex('10b504001148 94f68dff0004'.replace(' ', ''))
    jump(r, OWE_DESPAWN_BY_REPEL + 4, bytes.fromhex('114894f68dff0004'), f)
    # --- ふつうの むしよけが 切れたとき：むげんスプレーが オンなら「つかいますか？」を 出さず 切れた 文だけ（キットと 同じ）
    nat = code(r, '''
        push {lr}
    ''' + endless_check() + '''
        movs r1, r0
        ldr r0, =0x800D
        ldr r3, =0x%X
        bl 8f
        pop {r0}
        bx r0
    8:
        bx r3
        .ltorg
    ''' % (R + VAR_SET + 1))
    # 切れた 文：もとの Text_SprayWoreOff（0x841B007。eng_left が その場所で「{FD 02}の こうかが きれた…」に する）。
    #   EventScript_BufferSprayName（0x841AF1F）で {STR_VAR_1} に さいごに つかった スプレーの 名前を 入れてから 出す
    assert bytes(r.d[SPRAY_WORE_OFF - R:SPRAY_WORE_OFF - R + 6]) == b'\x6a\x04' + struct.pack('<I', BUFFER_SPRAY_NAME)
    wore = 0x41B007
    lock_msg = data(alloc_raw, tw, b'\x6a\x04' + struct.pack('<I', BUFFER_SPRAY_NAME) + b'\x0f\x00' + struct.pack('<I', R + wore) +
                    b'\x09\x03\x6b\x02')
    scr = data(alloc_raw, tw, b'\x23' + struct.pack('<I', R + nat + 1) + b'\x21\x0d\x80\x01\x00' +
               b'\x06\x01' + struct.pack('<I', R + lock_msg) + b'\x05' + struct.pack('<I', SPRAY_WORE_OFF))
    r.put(UPDATE_REPEL_SCRIPT_LIT, struct.pack('<I', R + scr), struct.pack('<I', SPRAY_WORE_OFF))

    for o in ITEM_MAX_CHECKS:
        r.put(o, struct.pack('<I', ITEM_ENDLESS - 1), struct.pack('<I', ITEM_ENDLESS - 2))
    # --- もらう：Journey の 新しい ゲームは オーキドの 研究所で はじまり、すぐに ずかんを もらう（キットの もらう 所の
    #   ずかんの あとの せつめい 0x83A7D0C は おとどけものの 場面の 中で、0x4055 が 6 から はじまるので もう 来ない）。
    #   ずかんの フラグを 立てる 所で むげんスプレーも だいじなものに 入れる（オフの まま。文は 出さない）。
    #   additem は Journey では どうぐの 見出しの 窓を 出すので、AddBagItem を じかに 呼ぶ
    it = struct.pack('<H', ITEM_ENDLESS)
    orig = bytes(r.d[NG_DEX_GET:NG_DEX_GET + 6])
    assert orig == b'\x29' + struct.pack('<H', FLAG_SYS_POKEDEX_GET) + b'\x25\xee\x01', orig.hex()
    assert bytes(r.d[ADD_BAG_ITEM:ADD_BAG_ITEM + 4]) == bytes.fromhex('000430b5')
    f = code(r, '''
        push {lr}
        ldr r0, =%d
        movs r1, #1
        ldr r3, =0x%X
        bl 8f
        pop {r0}
        bx r0
    8:
        bx r3
        .ltorg
    ''' % (ITEM_ENDLESS, R + ADD_BAG_ITEM + 1))
    ng = data(alloc_raw, tw, orig + b'\x23' + struct.pack('<I', R + f + 1) + b'\x03')   # …; callnative; return
    r.put(NG_DEX_GET, b'\x04' + struct.pack('<I', R + ng) + b'\x00', orig)      # call; nop
    #   もう ずかんを もっている（むげんスプレーの ない）セーブは、1かいの ママに 話しかけると わたしてくれる（キットの ママと 同じ）
    explain = text(tw, enc, 'むげんスプレーを オンにすると\\nよわい ポケモンが でてこない\\p'
                            'バッグから つかうと\\nオンと オフが きりかわる')
    lead = text(tw, enc, 'そうそう オーキドはかせが\\nこれを おいていったわよ')
    speakers = [(R + lead, MOM_TEXT), (R + explain, MOM_TEXT)]
    at = MOM_LOOKING_GREAT
    orig = bytes(r.d[at:at + 8])
    assert orig[:2] == b'\x0f\x00' and orig[6:8] == b'\x09\x04', orig.hex()
    body = bytearray(orig)
    body += b'\x2b' + struct.pack('<H', FLAG_SYS_POKEDEX_GET) + b'\x06\x00RETP'      # checkflag; goto_if lt（ずかんが ない）→ もどる
    body += b'\x47' + it + b'\x01\x00' + b'\x21\x0d\x80\x01\x00'                  # checkitem; compare VAR_RESULT, 1
    body += b'\x06\x01' + b'RETP'                                                   # goto_if eq → もどる
    body += b'\x0f\x00' + struct.pack('<I', R + lead) + b'\x09\x04'
    body += b'\x1a\x00\x80' + it + b'\x1a\x01\x80\x01\x00' + b'\x09\x00'            # giveitem（STD_OBTAIN_ITEM）
    body += b'\x21\x0d\x80\x00\x00' + b'\x06\x01' + b'RETP'                          # バッグが いっぱい
    body += b'\x0f\x00' + struct.pack('<I', R + explain) + b'\x09\x04'
    body += b'\x03'
    # RETP（もどる 所）は 最後の return を 指す
    base = data(alloc_raw, tw, bytes(len(body)))
    body = body.replace(b'RETP', struct.pack('<I', R + base + len(body) - 1))
    r.put(base, bytes(body), bytes(len(body)))
    r.put(at, b'\x04' + struct.pack('<I', R + base) + b'\x00\x00\x00', orig)
    # 話し手の 表に 新しい 文を 足す（名前は もとの ママの 文と 同じ）
    assert bytes(r.d[0x15D8AC:0x15D8AE]) == bytes.fromhex('124e') and bytes(r.d[0x15D8B6:0x15D8B8]) == bytes.fromhex('114c')
    sp, sn = u32(r.d, SPEAKER_LIT) - R, u32(r.d, SPEAKER_LIT + 4)
    rows = [bytes(r.d[sp + 12 * i:sp + 12 * i + 12]) for i in range(sn)]
    by_text = {u32(x, 0): x for x in rows}
    for t, who in speakers:
        rows.append(struct.pack('<I', t) + by_text[who][4:])
    nt = data(alloc_raw, tw, b''.join(rows))
    r.put(SPEAKER_LIT, struct.pack('<II', R + nt, len(rows)), struct.pack('<II', R + sp, sn))
    return 1


# ================================================================== #12 ランニングシューズを はやく
#   MovementAction_PlayerRun{Down,Up,Left,Right}_Step0（gMovementActionFuncs 0x85C6A60 の 0x35〜0x38）の
#   InitNpcForMovement（0x814A948）の はやさ MOVE_SPEED_FAST_1（1 マス 8 フレーム）→ FAST_2（6 フレーム。キットと 同じ）。
#   左右は directionOverwrite（よこの かいだん）の 分かれ道にも 1 つずつ ある（movs r3,#0x20 … subs r3,#0x1F で 1 に している）
RUN_SPEED = [(0x14B308, '0123', '0223'), (0x14B348, '0123', '0223'),
             (0x14B6FC, '1f3b', '1e3b'), (0x14B732, '0123', '0223'),
             (0x14B6AC, '1f3b', '1e3b'), (0x14B6E2, '0123', '0223')]
RUN_STEP0 = {0x35: 0x14B304, 0x36: 0x14B344, 0x37: 0x14B6EC, 0x38: 0x14B69C}
MOVEMENT_ACTION_FUNCS = 0x5C6A60
#   はしる アニメ（主人公の sAnim_Run{South,North,West,East}）の コマの ながさ 5,3,5,3 → 3,3,3,3（キットと 同じ。6 フレームで
#   1 マスなので 5 の ままだと 1 歩の あいだ ほとんど 同じ コマで すべって 見える）
RUN_ANIMS = (0x5D91D0, 0x5D91BC, 0x5D91A8, 0x5D9194)
#   つれあるきの ポケモン（FollowablePlayerMovement_Step、0x814BB00〜）：主人公の スプライトの はやさ（data[4]）が FAST_1 なら
#   WalkFast（FAST_1）、ほかは WalkNormal に している。FAST_2 の ときは RideWaterCurrent（FAST_2 で 歩く アニメ。
#   MOVEMENT_ACTION_RIDE_WATER_CURRENT_* 0x29〜0x2C）で ついて くるように
FOLLOW_SPEED_CMP = 0x14BB04


def patch_run(r, enc, alloc_raw, tw):
    for i, a in RUN_STEP0.items():
        tbl = u32(r.d, MOVEMENT_ACTION_FUNCS + 4 * i) - R
        assert u32(r.d, tbl) == R + a + 1, (hex(i), hex(u32(r.d, tbl)))
    for a, old, new in RUN_SPEED:
        r.put(a, bytes.fromhex(new), bytes.fromhex(old))
    for a in RUN_ANIMS:
        fr = list(struct.unpack_from('<5I', r.d, a))
        assert fr[4] == 0xFFFE and [(x >> 16) & 0x3F for x in fr[:4]] == [5, 3, 5, 3], [hex(x) for x in fr]
        new = [(x & ~0x3F0000) | (3 << 16) for x in fr[:4]]
        r.put(a, struct.pack('<4I', *new), struct.pack('<4I', *fr[:4]))
    # つれあるき
    walk_normal = u32(r.d, 0x14BBDC)
    walk_fast = u32(r.d, 0x14BBE0)
    assert bytes(r.d[walk_fast - R:walk_fast - R + 5]) == bytes([0x15, 0x15, 0x16, 0x17, 0x18])
    assert bytes(r.d[walk_normal - R:walk_normal - R + 5]) == bytes([0x08, 0x08, 0x09, 0x0A, 0x0B])
    tbl = data(alloc_raw, tw, bytes([0x29, 0x29, 0x2A, 0x2B, 0x2C, 0, 0, 0]))
    assert tbl % 4 == 0
    # 0x814BB04：add r2,sp,#4 ; cmp r3,#1 ; beq 0x814BB8A（WalkFast） ; ldr r3,=gWalkNormalMovementActions
    f = code(r, '''
        add r2, sp, #4
        cmp r3, #1
        beq 1f
        cmp r3, #2
        beq 2f
        ldr r3, =0x%X
        ldr r1, =0x0814BB0D
        bx r1
    1:
        ldr r3, =0x0814BB8B
        bx r3
    2:
        ldr r3, =0x%X
        ldr r1, =0x0814BB8D
        bx r1
        .ltorg
    ''' % (walk_normal, R + tbl))
    assert bytes(r.d[0x14BB8A:0x14BB8C]) == bytes.fromhex('154b')      # ldr r3,=gWalkFastMovementActions
    jump(r, FOLLOW_SPEED_CMP, bytes.fromhex('01aa012b3fd0344b'), f, reg='r1')
    return 1


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_nick(r, enc, alloc_raw, tw)
    n += patch_repel(r, enc, alloc_raw, tw)
    n += patch_run(r, enc, alloc_raw, tw)
    print('  kit_c の あき領域: プログラム %d バイト、データ %d バイト' % (USED['code'], USED['data']))
    return n
