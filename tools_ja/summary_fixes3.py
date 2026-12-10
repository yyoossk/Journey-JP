"""能力の画面（つよさをみる）の わざのページの直し（その 3）。

  build.py から  summary_fixes3.patch(r, enc, alloc_raw, tw)  で呼ぶ（summary_fixes2 の あと、ROM を書き出す前）。
  1. わざの PP「 8/ 8」の右はしの数字が わくで切れる
  2. 下の帯「START おぼえる Ⓐ せつめい」の Ⓐ の絵が「る」に重なる
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""

R = 0x08000000


# ---------------------------------------------------------------- 1. わざの PP
#   PP は 0x82ACAD6〜 で ConvertIntToDecimalStringN(gStringVar1, PP, 右寄せ, 2)・(gStringVar2, 最大 PP, 右寄せ, 2) にして、
#   DynamicPlaceholderTextUtil_ExpandPlaceholders(gStringVar4, 「{F7 00}/{F7 01}」0x90816F4)（0x82FCF3C）で つなげ、
#   小さいまどの x=0 から描く。1 けたの PP は頭に右寄せの空白（0x00）が入る。英語の空白は 6 ドット（数字と同じ）だが、
#   日本語では 空白は日本語の字（8 ドット）なので「 8/ 8」は 4 ドット右へずれて、右はしの「8」が わくで切れる。
#   → つなげたあと（0x2ACB0C）、gStringVar4 の空白を「FC 11 06」（6 ドット すすめる）に かえる
#   （トレーナーカードの じかん・お金のまど と同じく、空白のぶんを英語の幅にする）
PP_HOOK = 0x2ACB0C
PP_EN = bytes.fromhex('200050f015fa0122')   # movs r0,r4 ; bl 0x82FCF3C（ExpandPlaceholders）; movs r2,#1


def patch_pp(r, skipped):
    if bytes(r.src[PP_HOOK:PP_HOOK + 8]) != PP_EN or bytes(r.d[PP_HOOK:PP_HOOK + 8]) != PP_EN:
        skipped.append('%07X move PP' % PP_HOOK)
        return 0
    r.hook(PP_HOOK, PP_EN, '''
        movs r0, r4                 @ r4 = gStringVar4、r1 = 「{F7 00}/{F7 01}」
        ldr r3, =0x082FCF3D
        bl 9f
        ldr r0, =0x02003DB8         @ gStringVar1（もう使い終わった）へ うつす
        movs r1, #0
    1:
        ldrb r2, [r4, r1]
        strb r2, [r0, r1]
        adds r1, #1
        cmp r2, #0xFF
        bne 1b
        movs r3, r4                 @ gStringVar4 へ 書きもどす（空白 → FC 11 06）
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
        movs r2, #1                 @ もとの movs r2,#1
        ldr r3, =RET
        bx r3
    9:
        bx r3
        .ltorg
    ''')
    return 1


# ---------------------------------------------------------------- 2. 下の帯（わざのページ・コンテストわざのページ）
#   0x82AFC58：まど 5 に START の絵を x=10 に描き（0x82AFCDE movs r2,#10）、「Relearn」（0x90819A8）を x=36
#   （0x2AFD48 の 00 24 00 24 ＝ x・currentX）から、そのあと「Info」を 右はし 108 に そろえて描き、
#   その 10 ドット左に Ⓐ の絵を描く。日本語の「せつめい」は 32 ドット（Info は 19）なので Ⓐ が 66 まで来て、
#   36 から 32 ドットの「おぼえる」の「る」に重なる。
#   → 右はし（ほかのページと そろっている）は そのままにして、START の絵と「おぼえる」を 6 ドット左へ
#     （START x=4、おぼえる x=30。START と字の間は英語版と同じ 3 ドット、「る」と Ⓐ の間は 4 ドット）
#   START の絵の位置はページごとにちがう（右寄せの組）ので、ここだけ動かしても目立たない
BAR_START = 0x2AFCDE        # movs r2, #10
BAR_TEXT_X = 0x2AFD48       # ldr r2,[pc,#0x48]（0x82AFCFE）だけが使う


def patch_bar(r, skipped):
    if bytes(r.src[BAR_START:BAR_START + 2]) != b'\x0a\x22' or bytes(r.src[BAR_TEXT_X:BAR_TEXT_X + 4]) != b'\x00\x24\x00\x24':
        skipped.append('%07X summary bar' % BAR_START)
        return 0
    r.put(BAR_START, b'\x04\x22', b'\x0a\x22')
    r.put(BAR_TEXT_X, b'\x00\x1e\x00\x1e', b'\x00\x24\x00\x24')
    return 2


def patch(r, enc, alloc_raw, tw):
    skipped = []
    n = patch_pp(r, skipped)
    n += patch_bar(r, skipped)
    if skipped:
        print('summary_fixes3: 英語版とちがうので書かなかった:', skipped)
    return n
