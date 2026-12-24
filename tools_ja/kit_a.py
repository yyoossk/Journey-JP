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


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_60(r)
    return n
