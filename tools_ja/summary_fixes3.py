"""能力の画面（つよさをみる）の わざのページの直し（その 3）。

  build.py から  summary_fixes3.patch(r, enc, alloc_raw, tw)  で呼ぶ（summary_fixes2 の あと、ROM を書き出す前）。
  1. わざの PP「 8/ 8」の右はしの数字が わくで切れる
  2. 下の帯「START おぼえる Ⓐ せつめい」の Ⓐ の絵が「る」に重なる
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""

R = 0x08000000


# ---------------------------------------------------------------- 1. わざの PP
#   （アドレスは Journey v1.0.4）
#   PP は 0x826CE4C〜 で ConvertIntToDecimalStringN（0x823FA4C）(gStringVar1 0x0203BF54, PP, 右寄せ, 2)・
#   (gStringVar2 0x0203BE54, 最大 PP, 右寄せ, 2) にして、DynamicPlaceholderTextUtil_ExpandPlaceholders
#   （0x8132F28）(gStringVar4 0x0203B96C（r5）, 「{F7 00}/{F7 01}」0x8FAFEA4) で つなげ、
#   小さいまどの x=0 から描く。1 けたの PP は頭に右寄せの空白（0x00）が入る。英語の空白は 6 ドット（数字と同じ）だが、
#   日本語では 空白は日本語の字（8 ドット）なので「 8/ 8」は 4 ドット右へずれて、右はしの「8」が わくで切れる。
#   → つなげる呼び出し（0x26CE88 の bl）を はさみ、gStringVar4 の空白を「FC 11 06」（6 ドット すすめる）に かえる
#   （トレーナーカードの じかん・お金のまど と同じく、空白のぶんを英語の幅にする）
#   0x26CE88：bl 0x8132F28 ; ldr r3,[r4,#0x4c] ; movs r2,#1（r0・r1 は このあと 書きなおされるので 戻りに r1 を使う）
PP_HOOK = 0x26CE88
PP_EN = bytes.fromhex('c6f64ef8e36c0122')   # bl 0x8132F28（ExpandPlaceholders）; ldr r3,[r4,#0x4c]; movs r2,#1
EXPAND = 0x08132F29
GSTRINGVAR1 = 0x0203BF54


def patch_pp(r, skipped):
    if bytes(r.src[PP_HOOK:PP_HOOK + 8]) != PP_EN or bytes(r.d[PP_HOOK:PP_HOOK + 8]) != PP_EN:
        skipped.append('%07X move PP' % PP_HOOK)
        return 0
    r.hook(PP_HOOK, PP_EN, '''
        movs r0, r5                 @ r5 = gStringVar4、r1 = 「{F7 00}/{F7 01}」
        ldr r3, =0x%X
        bl 9f
        ldr r0, =0x%X         @ gStringVar1（もう使い終わった）へ うつす
        movs r1, #0
    1:
        ldrb r2, [r5, r1]
        strb r2, [r0, r1]
        adds r1, #1
        cmp r2, #0xFF
        bne 1b
        movs r3, r5                 @ gStringVar4 へ 書きもどす（空白 → FC 11 06）
    2:
        ldrb r2, [r0]
        adds r0, #1
        cmp r2, #0
        bne 3f
        movs r2, #0xFC
        strb r2, [r3]
        movs r2, #0x11
        strb r2, [r3, #1]
        movs r2, #6
        strb r2, [r3, #2]
        adds r3, #3
        b 2b
    3:
        strb r2, [r3]
        adds r3, #1
        cmp r2, #0xFF
        bne 2b
        ldr r3, [r4, #0x4c]         @ もとの ldr r3,[r4,#0x4c] ; movs r2,#1
        movs r2, #1
        ldr r1, =RET
        bx r1
    9:
        bx r3
        .ltorg
    ''' % (EXPAND, GSTRINGVAR1))
    return 1


# ---------------------------------------------------------------- 2. 下の帯（わざのページ・コンテストわざのページ）
#   （アドレスは Journey v1.0.4）0x826D4C8：まど 5 に START の絵を x=10 に描き（0x826D530 movs r2,#10）、
#   「Relearn」（0x8FAFF70）を AddTextPrinterParameterized4（0x81B0400）で x=36（0x826D546 movs r2,#0x24）から、
#   そのあと「Info」を 右はし 108 に そろえて描き（0x826D028）、その 10 ドット左に Ⓐ の絵を描く。
#   日本語の「せつめい」は 32 ドット（Info は 19）なので Ⓐ が 66 まで来て、36 から 32 ドットの「おぼえる」の「る」に重なる。
#   → 右はし（ほかのページと そろっている）は そのままにして、START の絵と「おぼえる」を 6 ドット左へ
#     （START x=4、おぼえる x=30。START と字の間は英語版と同じ 3 ドット、「る」と Ⓐ の間は 4 ドット）
#   START の絵の位置はページごとにちがう（右寄せの組）ので、ここだけ動かしても目立たない
#   （v1.0.1 では x は 0x2AFD48 の定数 00 24 00 24 だったが、v1.0.4 では movs r2,#0x24 の命令）
BAR_START = 0x26D530        # movs r2, #10
BAR_TEXT_X = 0x26D546       # movs r2, #0x24


def patch_bar(r, skipped):
    if bytes(r.src[BAR_START:BAR_START + 2]) != b'\x0a\x22' or bytes(r.src[BAR_TEXT_X:BAR_TEXT_X + 2]) != b'\x24\x22':
        skipped.append('%07X summary bar' % BAR_START)
        return 0
    r.put(BAR_START, b'\x04\x22', b'\x0a\x22')
    r.put(BAR_TEXT_X, b'\x1e\x22', b'\x24\x22')
    return 2


def patch(r, enc, alloc_raw, tw):
    skipped = []
    n = patch_pp(r, skipped)
    n += patch_bar(r, skipped)
    if skipped:
        print('summary_fixes3: 英語版とちがうので書かなかった:', skipped)
    return n
