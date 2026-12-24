"""じょうたい いじょうの しるし（どく・まひ・ねむり・こおり・やけど・しもやけ）が 灰色の 四角や 星・三角に なるのを直す。

  Journey は しるしを 字として 書く：0x8457B43〜 の 文「F9 1C」こおり・「F9 1D」やけど・「F9 1E」しもやけ・
  「F9 19」どく（もうどくも）・「F9 1A」まひ・「F9 1B」ねむり を、たたかいの わく などで 字体 16
  （16x16 の 英語の 字体。0x274EBC の FontFunc）で 描く。字体 16 の 字の絵（0x8718C6C、幅は 0x8718A2C）の
  0x119〜0x11E に「PSN」「PAR」「SLP」「FRZ」「BRN」「FBT」の わくの 絵が ある。
  build.py の font（patch_japanese_font）が 字体 16 を 描くときに FONT_NORMAL（1）の 日本語の 字に
  かえている（0x274EC8 の movs r2,#16 → #1）ので、F9 19〜1E も 日本語の 字体の 字で 描かれていた
  （日本語の 字体の F9 19・1A は 星・三角、F9 1B〜1D は 灰色の 四角）。
  → 字体 16 の FontFunc を 呼ばれる たびに、つぎの 字が F9 19〜1E なら 字体 16（英語の しるしの 絵）、
    ほかは いままでどおり 1（日本語の FONT_NORMAL）に する（字体の 番号は 字を 描く ときだけ 見る。
    はじめの 1 回だけ 0x21 の bit7 を 立てるのも もとと 同じ）。
  build.py の font の あとで よぶ:  status_icon_fix.patch(r)
"""

R = 0x08000000
FONTFUNC16 = 0x274EBC          # FontFunc（字体 16）。21 23 c3 5c 00 b5 7f 2b …
RENDER_TEXT = 0x27448C         # RenderText（font の フックが 入口に ある）
STATUS_STR = 0x457B43          # F9 1C FF  F9 1D FF  F9 1E FF  F9 19 FF  F9 1A FF  F9 1B FF


def patch(r):
    src = r.src
    assert src[STATUS_STR:STATUS_STR + 18] == bytes.fromhex('f91cff f91dff f91eff f919ff f91aff f91bff'.replace(' ', ''))
    # 0x274EBC〜0x274EDF（もとの FontFunc 16）。0x274EC8 は font が #16 → #1 に かえた あと
    assert src[FONTFUNC16:FONTFUNC16 + 0x24] == bytes.fromhex(
        '2123c35c00b57f2b08d829231022c254020020325178a93b0b435370fff7d8fa02bc0847')
    assert bytes(r.d[FONTFUNC16 + 0xC:FONTFUNC16 + 0xE]) == b'\x01\x22', 'font（0x274EC8 #16 → #1）の あとで よぶ'
    r.hook(FONTFUNC16, bytes.fromhex('2123c35c00b57f2b'), '''
        push {lr}
        movs r3, #0x21
        ldrb r1, [r0, r3]
        cmp r1, #0x7F
        bhi 1f
        movs r2, #0x80
        orrs r1, r2
        strb r1, [r0, r3]
    1:
        movs r2, #1                 @ ふだんは 日本語の FONT_NORMAL
        ldr r3, [r0]
        ldrb r1, [r3]
        cmp r1, #0xF9
        bne 2f
        ldrb r1, [r3, #1]
        cmp r1, #0x19
        blo 2f
        cmp r1, #0x1E
        bhi 2f
        movs r2, #16                @ じょうたい いじょうの しるし：英語の 字体 16 の 絵
    2:
        movs r3, #0x29
        strb r2, [r0, r3]
        ldr r3, =0x%X
        bl 9f
        pop {r1}
        bx r1
    9:
        bx r3
        .ltorg
    ''' % (R + RENDER_TEXT + 1))
    return 1
