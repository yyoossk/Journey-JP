"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_a）。場所は Journey v1.0.4。

  build.py から  kit_a.patch(r, enc, alloc_raw, tw)  で呼ぶ（orig_fixes のあと）。
  キット（kit/gunk_v1.12.2、ソースは yyoossk/FireRed-Gunk-JP）の 機能一覧の 番号（kit/gunk_v1.12.2/kit_features.md の #）:
    #60 進化で わざを 覚える「わすれさせますか？」で A と B を 同じ フレームに 押すと 画面が 真っ暗
    #16 わざを 覚えるときの「わすれさせますか？」「あきらめますか？」の カーソルを「いいえ」から
    #5  てもちの メニューから わざを わすれさせる
  キットの アドレス・patch_port.py は ファイアレッド用なので つかわない。expansion（pokeemerald-expansion 1.17.2、
  ../exp117）の ソースと Journey の ROM の 逆アセンブルから 同じ所を さがして 書きかえる。
  書きかえる所は、どれも 英語版 v1.0.4 の元のバイト（r.src）と いまの中身（r.d）を 確かめてから 書く。
  確かめの道具：tools_ja/testkit/kit_a/

  場所の名前（v1.0.4）
    Task_EvolutionScene 0x814F944（tLearnMoveState = data[6]、EVOSTATE_REPLACE_MOVE = 22、MVSTATE_HANDLE_YES_NO = 4）
    gBattleCommunication 0x02002954（[1] が はい／いいえ の カーソル）
    BattleCreateYesNoCursorAt 0x80B3DAC、HandleBattleWindow 0x80B2A14
    gMain 0x03006A18（newKeys は +0x2E）、gTasks 0x03006F78、sMenu 0x02035530
    CreateYesNoMenu 0x81AFB44、CreateYesNoMenuWithCallbacks 0x81B0A24、Menu_MoveCursorNoWrapAround 0x81AF034
"""
import struct

R = 0x08000000

MENU_MOVE_CURSOR = 0x1AF034        # Menu_MoveCursorNoWrapAround(s8 delta)


def _same(r, off, b, what):
    b = bytes.fromhex(b) if isinstance(b, str) else b
    assert bytes(r.src[off:off + len(b)]) == b and bytes(r.d[off:off + len(b)]) == b, \
        ('kit_a: 英語版と ちがう', what, hex(off), bytes(r.src[off:off + len(b)]).hex(), bytes(r.d[off:off + len(b)]).hex(), b.hex())
    return b


def _put(r, off, old, new, what):
    old = _same(r, off, old, what)
    new = bytes.fromhex(new) if isinstance(new, str) else new
    assert len(new) == len(old), (what, len(new), len(old))
    r.put(off, new, old)


# ---------------------------------------------------------------- #60 進化の画面で A＋B → 真っ暗
#   Task_EvolutionScene の MVSTATE_HANDLE_YES_NO（evolution_scene.c）：
#     if (JOY_NEW(A_BUTTON)) { … if (はい) { state = YesState; if (state == SHOW_MOVE_SELECT) 黒へ フェード } }
#     if (JOY_NEW(B_BUTTON)) { … state = NoState; }      ← A と 同じ フレームでも 見る
#   A で「はい」→ 黒へ フェードを はじめた 同じ フレームに B で「いいえ」（→「あきらめますか？」）に かわり、
#   わざを えらぶ 画面に 行かないまま 黒の まま 進む（キットの 機能一覧「元のファイアレッドからあるバグの修正」と 同じ）。
#   ROM（v1.0.4）：A の 処理の 終わりの 2 つの 道（0x81505D2：いいえ、0x81505E0：はい）が
#     ldrh r3,[r6,#0x2e]（gMain.newKeys を 読みなおす）; b 0x81500BE（B を 見る）
#   → ldrh を movs r3,#0 に して、A を 押した フレームは B を 見ない（キットの patch16(0x080D03DA…) と 同じ 考え）。
#   通信の 進化（Task_TradeEvolutionScene）は Menu_ProcessInputNoWrapClearOnChoose で A を 先に かえすので 起きない。
EVO_A_NO = 0x1505D2
EVO_A_YES = 0x1505E0


def patch_60(r):
    _same(r, 0x1500B4, '01 22 f3 8d 1a 42 00 d0 76 e2 9b 07 00 d4 7e e4', '#60 A と B の 判定')
    _put(r, EVO_A_NO, 'f3 8d 73 e5', '00 23 73 e5', '#60 A いいえ')
    _put(r, EVO_A_YES, 'f3 8d 6c e5', '00 23 6c e5', '#60 A はい')
    return 2


# ---------------------------------------------------------------- #16 わざを 覚えるときの はい／いいえ を「いいえ」から
#   expansion は どれも「はい」から。A の 連打で わざを うっかり わすれさせないように、わすれさせるか と あきらめるか を
#   聞く 画面の はじめの カーソルを「いいえ」に する（キットと 同じ。ほかの はい／いいえ は そのまま）。
#   1) 進化（Task_EvolutionScene の MVSTATE_PRINT_YES_NO。わすれさせますか と あきらめますか の 両方が ここ）：
#        0x8150080 movs r0,#0 ; strb r4,[r3,#1]（sEvoCursorPos = 0）; bl BattleCreateYesNoCursorAt
#        → movs r0,#1 ; strb r0,[r3,#1]
#   2) 通信の 進化（Task_TradeEvolutionScene の T_MVSTATE_PRINT_YES_NO）：CreateYesNoMenu(…, 0xA8, 0xE, 0) の
#        さいごの 引数 0x814F17A movs r3,#0 → #1
#   3) たたかいの レベルアップ（Cmd_yesnoboxlearnmove・Cmd_yesnoboxstoplearningmove の case 0。どちらも
#      gBattleScripting.learnMoveState（+0x1F）を ふやし、gBattleCommunication[1] = 0、BattleCreateYesNoCursorAt(0) を
#      CopyToBgTilemapBufferRect_ChangePalette(0, {1,2}, 0x19, 9 + 2×0, 1, 2, 0x11) に ひらいた 形）：
#        カーソルの 数を 1、y を 9 → 11 に。同じ 長さに 入れかえ（カーソルの 値は 1 の 入った r3 で 書く）
#   4) バッグ（Journey の バッグ。てもちが 左に ならぶ 画面で ふしぎなアメ・わざマシン など）：はい／いいえ は
#      0x82459A8 が CreateYesNoMenuWithCallbacks(taskId, …, funcs = [バッグ+0x1D80]) で 出す（いろいろな 質問で 共通）。
#      funcs が わざを わすれさせるか の 表（ふしぎなアメ など レベルで 覚える とき 0x8FA95C4、わざマシン 0x8FA9484）の
#      ときだけ、出した あとで Menu_MoveCursorNoWrapAround(1)。
#      Journey の バッグでは「いいえ」で すぐ「おぼえずに おわった」（あきらめますか は 出ない）
#   5) わざを おもいださせる（ステータスの START・ナナミ など。chooseboxmon.c の LearnMove）：ASK_REPLACEMENT_2
#      （「わすれさせますか？」0x81013AE）の ui->askConfirmation()（bl 0x81014D0＝bx r3）を、呼んだ あとで カーソルを
#      1 つ 下げる 関数に。「〜を おしえる？」（PROMPT_BEFORE_LEARNING、0x810135A）は そのまま。
#      「あきらめますか？」（REFUSE_REPLACE_2、0x810122C）も「はい」からの まま：expansion の LearnMove は ここで
#      「いいえ」だと すぐ わすれる わざを えらぶ 画面（WANT_REPLACE）へ 行く（ファイアレッドの ように「わすれさせますか？」へ
#      もどらない）ので、「いいえ」からに すると A の 連打で わすれさせてしまう。「はい」からなら A の 連打で あきらめる
#   6) てもちの メニュー（expansion の party_menu.c。Journey では バッグが 自分の 画面で 覚えさせるので ふだんは 通らないが、
#      ほかの 道（バッグ以外から どうぐを 使う など）で 通った ときも 同じに）：Task_ReplaceMoveYesNo（0x8253C54。
#      PartyMenuDisplayYesNoMenu を ひらいた CreateYesNoMenu(…, 0x8E, 13, 0)）の さいごの 引数 0x8253C64 movs r3,#0 → #1。
#      つぎの Task_HandleReplaceMoveYesNoInput（0x8259A74）は 0 で「どの わざを わすれさせたい？」（0x8FA6BD8）。
#      あきらめますか（StopLearningMovePrompt 0x82599A0）は Journey では 聞かずに「おぼえずに おわった」
BAG_YESNO_BL = 0x2459E8            # bl CreateYesNoMenuWithCallbacks（0x81B0A24）
BAG_FORGET_FUNCS = 0x08FA95C4      # {はい 0x824CC59, いいえ 0x824CBB9}（ふしぎなアメ など）
BAG_FORGET_FUNCS_TM = 0x08FA9484   # {はい 0x824CCE9, いいえ 0x824CC49}（わざマシン）
LEARN_ASK_REPLACE = 0x1013AE       # bl 0x81014D0（ldr r3,[r6] のあと）


def _ldr_lit(pc, rd, lit):
    """Thumb の ldr rd,[pc,#imm]（pc の 命令の 場所 → lit の 場所）"""
    base = (pc + 4) & ~3
    assert lit >= base and (lit - base) % 4 == 0 and (lit - base) // 4 < 256, (hex(pc), hex(lit))
    return struct.pack('<H', 0x4800 | (rd << 8) | ((lit - base) // 4))


def _battle_yesno(r, at, sp_src, rcur):
    """たたかいの はい／いいえ の case 0 の 後半（at から 13 命令）を「いいえ」から に 入れかえる"""
    h = lambda x: struct.pack('<H', x)
    old = bytes(r.src[at:at + 26])
    # ldr r3,=gBattleCommunication ; strb rcur,[r3,#1] ; ldr r3,=src ; str r3,[sp,#sp_src] ; movs r3,#0x11 ; str r3,[sp,#8]
    # subs r3,#0xf ; str r3,[sp,#4] ; subs r3,#1 ; str r3,[sp] ; movs r2,#0x19 ; movs r0,#0 ; adds r3,#8
    lit_bc = ((at + 4) & ~3) + 4 * (old[0])
    lit_src = ((at + 4 + 4) & ~3) + 4 * (old[4])
    want = (_ldr_lit(at, 3, lit_bc) + h(0x7058 | rcur) + _ldr_lit(at + 4, 3, lit_src) + h(0x9300 | sp_src // 4)
            + bytes.fromhex('1123 0293 0f3b 0193 013b 0093 1922 0020 0833'))
    assert old == want, ('#16 たたかい', hex(at), old.hex(), want.hex())
    assert struct.unpack_from('<I', r.src, lit_bc)[0] == 0x02002954, hex(lit_bc)
    assert struct.unpack_from('<I', r.src, lit_src)[0] == 0x00020001, hex(lit_src)
    new = (_ldr_lit(at, 3, lit_src) + h(0x9300 | sp_src // 4)
           + bytes.fromhex('1123 0293 0f3b 0193 013b 0093')
           + _ldr_lit(at + 16, 2, lit_bc) + h(0x7053)          # ldr r2,=gBattleCommunication ; strb r3,[r2,#1]（r3 = 1）
           + bytes.fromhex('1922 0020 0a33'))                  # movs r2,#0x19 ; movs r0,#0 ; adds r3,#10（y = 11）
    assert len(new) == 26
    _put(r, at, old, new, '#16 たたかい')


def patch_16(r):
    n = 0
    # 1) 進化
    _same(r, 0x15007E, '9e 4b', '#16 進化 ldr r3,=gBattleCommunication')
    _put(r, 0x150080, '00 20 5c 70 63 f7 92 fe', '01 20 58 70 63 f7 92 fe', '#16 進化')
    n += 1
    # 2) 通信の 進化
    _same(r, 0x14F17C, '0e 22 a8 21 9c 48 60 f0 df fc', '#16 通信の 進化 CreateYesNoMenu')
    _put(r, 0x14F17A, '00 23', '01 23', '#16 通信の 進化')
    n += 1
    # 3) たたかい（Cmd_yesnoboxlearnmove・Cmd_yesnoboxstoplearningmove）
    _same(r, 0x0B3986, '0d 23 1d 22 08 21 18 20 00 94 ff f7 40 f8 0c 21', '#16 たたかい 1')
    _same(r, 0x0B3A40, '0d 23 1d 22 08 21 18 20 00 95 fe f7 e3 ff 0c 21', '#16 たたかい 2')
    _battle_yesno(r, 0x0B39A2, 0x0C, 4)       # strb r4,[r3,#1]
    _battle_yesno(r, 0x0B3A5C, 0x14, 5)       # strb r5,[r3,#1]
    n += 2
    # 4) バッグ
    wrap = r.add_code('''
        push {r4, lr}
        sub sp, #16
        ldr r4, [sp, #24]
        str r4, [sp, #0]
        ldr r4, [sp, #28]
        str r4, [sp, #4]
        ldr r4, [sp, #32]
        str r4, [sp, #8]
        ldr r4, [sp, #36]
        str r4, [sp, #12]
        ldr r4, =0x081B0A25
        bl 1f
        ldr r0, [sp, #12]
        ldr r1, =0x%08X
        cmp r0, r1
        beq 3f
        ldr r1, =0x%08X
        cmp r0, r1
        bne 2f
3:      movs r0, #1
        ldr r4, =0x%08X
        bl 1f
2:      add sp, #16
        pop {r4}
        pop {r0}
        bx r0
1:      bx r4
        .ltorg
    ''' % (BAG_FORGET_FUNCS, BAG_FORGET_FUNCS_TM, R + MENU_MOVE_CURSOR + 1))
    _same(r, BAG_YESNO_BL - 0x12, '0e 23 02 93 0d 3b 01 93 01 33 00 93 01 22 00 23 05 49', '#16 バッグ 引数')
    _same(r, 0x2459F8, struct.pack('<I', 0x0203C204), '#16 バッグ の 入れ物')
    _same(r, BAG_FORGET_FUNCS - R, struct.pack('<II', 0x0824CC59, 0x0824CBB9), '#16 バッグ ふしぎなアメ の 表')
    _same(r, BAG_FORGET_FUNCS_TM - R, struct.pack('<II', 0x0824CCE9, 0x0824CC49), '#16 バッグ わざマシン の 表')
    r.long_bl(BAG_YESNO_BL, wrap, _same(r, BAG_YESNO_BL, '6b f7 1c f8', '#16 バッグ bl'))
    n += 1
    # 5) わざを おもいださせる（LearnMove）
    ask = r.add_code('''
        push {r4, lr}
        bl 1f
        movs r0, #1
        ldr r4, =0x%08X
        bl 2f
        pop {r4}
        pop {r0}
        bx r0
1:      bx r3
2:      bx r4
        .ltorg
    ''' % (R + MENU_MOVE_CURSOR + 1))
    _same(r, 0x1013AC, '33 68', '#16 LearnMove ASK_REPLACEMENT_2 ldr r3,[r6]')
    _same(r, 0x1013B2, '07 20', '#16 LearnMove → ASK_REPLACEMENT_3')
    _same(r, 0x1014D0, '18 47', '#16 bx r3')
    r.long_bl(LEARN_ASK_REPLACE, ask, _same(r, LEARN_ASK_REPLACE, '00 f0 8f f8', '#16 LearnMove 1'))
    n += 1
    # 6) てもちの メニュー
    _same(r, 0x253C54, '00 06 10 b5 04 0e 0a 48 1e f0 a0 fe 01 28 0b d0', '#16 てもち Task_ReplaceMoveYesNo')
    _same(r, 0x253C66, '0d 22 8e 21 07 48 5b f7 6a ff', '#16 てもち CreateYesNoMenu')
    _same(r, 0x253C90, struct.pack('<I', 0x08259A75), '#16 てもち つぎ')
    _same(r, 0x259AB4, struct.pack('<I', 0x08FA6BD8), '#16 てもち どの わざを わすれさせたい？')
    _put(r, 0x253C64, '00 23', '01 23', '#16 てもち')
    n += 1
    return n


# ---------------------------------------------------------------- #5 てもちの メニューから わざを わすれさせる
#   キット（port-overlay/src/hooks/hk_party_menu.c・data/hooks/party_forget.s）と 同じ 流れ：
#     てもちの メニューに「わすれさせる」（タマゴでなく、わざが 2 つ 以上 のとき）→ つよさを みる の わざを えらぶ 画面
#     （セキチクの わざわすれと 同じ。B で やめる）→ フィールドに もどって「〜の 〜を わすれさせますか？」（はい／いいえ）
#     → ファンファーレ「〜は 〜の つかいかたを きれいに わすれた！」
#   Journey の てもちの メニュー（SetPartyMonFieldSelectionActions 0x825389C）は
#     つよさをみる・（フィールドの わざ）・いれかえ・どうぐ・ずかん・（しんか）・（ステへんこう）・やめる。
#   「わすれさせる」は やめる の まえに 足す（ほかの 並びは かえない）。actions は 9 こまで（+0x22〜、数は +0x2B）なので、
#   やめる の まえで 8 こ 以上 なら 足さない。
#   項目の 表 sCursorOptions（0x8FABE98、{文, 関数} × 31。31 から 上は フィールドの わざ）は 広げずに、Journey で
#   使われない 16（MENU_STORE「あずける」：バトルピラミッドの どうぐを あずける ときだけ。Journey に ピラミッドは ない）を
#   「わすれさせる」に つかう。
#   うごき（expansion の 関数を 呼ぶ）：
#     CursorCb：PlaySE(SE_SELECT)；gSpecialVar_0x8004 = gPartyMenu.slotId；exitCallback = CB2；黒へ フェード；
#               task = Task_ClosePartyMenuAndSetCB2（CursorCb_Summary 0x8255AD4 と 同じ 形）
#     CB2   ：MoveDeleterChooseMoveToForget（Journey の special 222、0x8260FF4）を 呼んで、gFieldCallback を 下の 関数に
#     フィールドに もどったら：ScriptContext_SetupScript(スクリプト)；ScriptContext_Stop；FieldCB_ContinueScriptHandleMusic
#     スクリプト：VAR_0x8005 が 4（やめた）なら おわり。special 224（BufferMoveDeleterNicknameAndMove）→ はい／いいえ →
#               special 223（MoveDeleterForgetMove）→ playfanfare MUS_MOVE_DELETED → 文
#     （Journey の special の 番号は expansion より 1 つ 大きい。セキチクの わざわすれ（0x8330743〜）と 同じ 番号）
PM_ACTIONS_CANCEL = 0x253A7A       # SetPartyMonFieldSelectionActions の さいごの AppendToList(…, MENU_CANCEL1)
CURSOR_OPTIONS = 0xFABE98
MENU_FORGET = 16                   # MENU_STORE を つかう
APPEND_TO_LIST = 0x23C588
GET_MON_DATA = 0x1EC9AC
PLAY_SE = 0x237D2C
FADE = 0x1CC724                    # BeginNormalPaletteFade
CLOSE_TASK = 0x08254071            # Task_ClosePartyMenuAndSetCB2
PM_INTERNAL = 0x0203C27C           # sPartyMenuInternal（+0x11 が gPartyMenu.slotId）
VAR_8004 = 0x02004842
GTASKS = 0x03006F78
MOVE_DELETER_CHOOSE = 0x260FF4
FIELD_CALLBACK = 0x03006E98        # gFieldCallback
FIELD_CB_CONTINUE = 0x08162B4D     # FieldCB_ContinueScriptHandleMusic
SCRIPT_SETUP = 0x22711C            # ScriptContext_SetupScript
SCRIPT_STATUS = 0x03002009         # sGlobalScriptContextStatus（1 = CONTEXT_WAITING：ScriptContext_Stop）
MON_DATA_MOVE2 = 0x15
MON_DATA_IS_EGG = 0x36


def patch_5(r, enc, alloc_raw, tw):
    # ---- 文とスクリプト
    t_ask = tw.alloc(enc('{STR_VAR_1}の\\n{STR_VAR_2}を わすれさせますか？'))
    t_done = tw.alloc(enc('{STR_VAR_1}は {STR_VAR_2}の\\nつかいかたを きれいに わすれた！'))
    t_menu = tw.alloc(enc('わすれさせる'))
    sc = bytearray()
    sc += b'\x69'                                              # lockall
    sc += b'\x21' + struct.pack('<HH', 0x8005, 4)              # compare_var_to_value VAR_0x8005, MAX_MON_MOVES
    j1 = len(sc) + 2; sc += b'\x06\x01' + b'\0\0\0\0'          # goto_if_eq おわり
    sc += b'\x25' + struct.pack('<H', 224)                     # special BufferMoveDeleterNicknameAndMove
    sc += b'\x0f\x00' + struct.pack('<I', R + t_ask)           # msgbox …, MSGBOX_YESNO
    sc += b'\x09\x05'
    sc += b'\x21' + struct.pack('<HH', 0x800D, 0)              # compare VAR_RESULT, NO
    j2 = len(sc) + 2; sc += b'\x06\x01' + b'\0\0\0\0'          # goto_if_eq おわり
    sc += b'\x25' + struct.pack('<H', 223)                     # special MoveDeleterForgetMove
    sc += b'\x31' + struct.pack('<H', 378)                     # playfanfare MUS_MOVE_DELETED
    sc += b'\x32'                                              # waitfanfare
    sc += b'\x0f\x00' + struct.pack('<I', R + t_done)          # msgbox …, MSGBOX_DEFAULT
    sc += b'\x09\x04'
    end = len(sc)
    sc += b'\x6b\x02'                                          # releaseall ; end
    script = alloc_raw(tw, bytes(sc))
    for j in (j1, j2):
        struct.pack_into('<I', sc, j, R + script + end)
    r.put(script, bytes(sc))

    # ---- 使う 関数が 英語版と 同じか
    _same(r, MOVE_DELETER_CHOOSE, '00 b5 0a 4b 1b 78 0a 48 0a 4a 01 3b 81 b0 1b 06 12 78 09 49 00 90 1b 0e 04 20', '#5 MoveDeleterChooseMoveToForget')
    _same(r, 0x261030, struct.pack('<II', FIELD_CALLBACK, FIELD_CB_CONTINUE), '#5 gFieldCallback・FieldCB_ContinueScriptHandleMusic')
    _same(r, 0x261028, struct.pack('<I', VAR_8004), '#5 gSpecialVar_0x8004')
    _same(r, 0x255B10, struct.pack('<IIII', PM_INTERNAL, 0x08254255, GTASKS, CLOSE_TASK), '#5 CursorCb_Summary の 表')
    _same(r, 0x2515A4, struct.pack('<I', PM_INTERNAL), '#5 gPartyMenu.slotId（CB2_ShowPokemonSummaryScreen）')
    _same(r, 0x227174, struct.pack('<I', SCRIPT_STATUS - 5), '#5 sGlobalScriptContext')
    _same(r, 0x227068, '02 4b 58 79', '#5 ScriptContext_IsEnabled（+5 が 状態）')
    _same(r, 0x2EA798 + 4 * 222, struct.pack('<III', R + MOVE_DELETER_CHOOSE + 1, 0x082610DD, 0x0826106D), '#5 special 222〜224')
    _same(r, 0x330743, '25 de 00', '#5 セキチクの わざわすれ の special 222')
    _same(r, 0x330753, '25 e0 00', '#5 セキチクの わざわすれ の special 224')
    _same(r, 0x330789, '25 df 00', '#5 セキチクの わざわすれ の special 223')
    _same(r, 0x253774, struct.pack('<I', PM_INTERNAL), '#5 CreateSelectionWindow の sPartyMenuInternal')
    _same(r, 0x25AC10, struct.pack('<I', R + CURSOR_OPTIONS), '#5 sCursorOptions を 指す 所')

    fieldcb = r.add_code('''
        push {r4, lr}
        ldr r0, =0x%08X
        ldr r3, =0x%08X
        bl 1f
        ldr r3, =0x%08X
        movs r2, #1
        strb r2, [r3]
        ldr r3, =0x%08X
        bl 1f
        pop {r4}
        pop {r0}
        bx r0
1:      bx r3
        .ltorg
    ''' % (R + script, R + SCRIPT_SETUP + 1, SCRIPT_STATUS, FIELD_CB_CONTINUE))
    cb2 = r.add_code('''
        push {r4, lr}
        ldr r3, =0x%08X
        bl 1f
        ldr r3, =0x%08X
        ldr r2, =0x%08X
        str r2, [r3]
        pop {r4}
        pop {r0}
        bx r0
1:      bx r3
        .ltorg
    ''' % (R + MOVE_DELETER_CHOOSE + 1, FIELD_CALLBACK, R + fieldcb + 1))
    cursorcb = r.add_code('''
        push {r4, r5, lr}
        sub sp, #4
        lsls r5, r0, #24
        lsrs r5, r5, #24
        movs r0, #5
        ldr r3, =0x%08X
        bl 1f
        ldr r3, =0x%08X
        movs r2, #0x11
        ldrsb r2, [r3, r2]
        ldr r1, =0x%08X
        strh r2, [r1]
        ldr r3, [r3]
        ldr r2, =0x%08X
        str r2, [r3, #4]
        movs r3, #0
        str r3, [sp]
        movs r0, #1
        rsbs r0, r0, #0
        movs r1, #0
        movs r2, #0
        movs r3, #16
        ldr r4, =0x%08X
        bl 2f
        lsls r3, r5, #2
        adds r3, r3, r5
        lsls r3, r3, #3
        ldr r2, =0x%08X
        ldr r1, =0x%08X
        str r1, [r3, r2]
        add sp, #4
        pop {r4, r5}
        pop {r0}
        bx r0
1:      bx r3
2:      bx r4
        .ltorg
    ''' % (R + PLAY_SE + 1, PM_INTERNAL, VAR_8004, R + cb2 + 1, R + FADE + 1, GTASKS, CLOSE_TASK))
    tail = r.add_code('''
        push {r4, r5, lr}
        movs r4, r0
        ldr r5, =0x%08X
        movs r1, #0x%X
        ldr r3, =0x%08X
        bl 1f
        cmp r0, #0
        bne 9f
        movs r0, r4
        movs r1, #0x%X
        ldr r3, =0x%08X
        bl 1f
        cmp r0, #0
        beq 9f
        ldr r0, [r5]
        movs r1, r0
        adds r1, #0x2b
        ldrb r2, [r1]
        cmp r2, #7
        bhi 9f
        adds r0, #0x22
        movs r2, #%d
        ldr r3, =0x%08X
        bl 1f
9:      ldr r0, [r5]
        movs r1, r0
        adds r1, #0x2b
        adds r0, #0x22
        movs r2, #2
        ldr r3, =0x%08X
        bl 1f
        pop {r4, r5}
        pop {r0}
        bx r0
1:      bx r3
        .ltorg
    ''' % (PM_INTERNAL, MON_DATA_IS_EGG, R + GET_MON_DATA + 1, MON_DATA_MOVE2, R + GET_MON_DATA + 1, MENU_FORGET,
           R + APPEND_TO_LIST + 1, R + APPEND_TO_LIST + 1))

    # ---- 項目の 表の 16（あずける → わすれさせる）
    ent = CURSOR_OPTIONS + 8 * MENU_FORGET
    assert bytes(r.src[ent:ent + 8]) == struct.pack('<II', 0x084A8095, 0x0825A4A9), bytes(r.src[ent:ent + 8]).hex()
    _same(r, ent + 4, struct.pack('<I', 0x0825A4A9), '#5 CursorCb_Store')
    r.put(ent, struct.pack('<II', R + t_menu, R + cursorcb + 1))
    # ---- てもちの メニューの さいご：ldr r0,[sp]（ポケモン）; bl tail; nop × 5
    old = _same(r, PM_ACTIONS_CANCEL, '5b 46 18 68 01 00 02 22 2b 31 22 30 e8 f7 7f fd', '#5 AppendToList(MENU_CANCEL1)')
    _same(r, PM_ACTIONS_CANCEL + 16, '18 b0 f0 bc', '#5 さいご（add sp,#0x60 ; pop）')
    _same(r, 0x2538BA, '00 93', '#5 [sp] = &gPlayerParty[slot]')
    r.put(PM_ACTIONS_CANCEL, b'\x00\x98' + old[2:6] + b'\xc0\x46' * 5, old)
    r.long_bl(PM_ACTIONS_CANCEL + 2, tail, old[2:6])
    return 4


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_60(r)
    n += patch_16(r)
    n += patch_5(r, enc, alloc_raw, tw)
    return n
