"""ボックスの START の小さい窓（右・左の パネル）で、ニックネームが 8 文字から 切れて「Lv100」に くっつくのを直す。

  build.py から  box_info_fix.patch(r)  で呼ぶ。
  パネルの窓（テンプレート 0x8FAD3A4〜：1 と 7 が ニックネーム 8×2 タイル、2 と 8 が Lv 4×2 タイル、あいだに 1 タイル）。
  ニックネームは 0x8264314〜 で GetFontIdToFit（0x827592C：字体 12、58 ドット）の字体で x 6 に書く。
  日本語の字は いちばん せまい字体（11 など）でも 8 ドットで、字の あいだ（letterSpacing）も 描くときに足さない
  （build.py の 0x2740E8）ので、8 文字（64 ドット）から 窓の はし（58）で 切れる。
  → ニックネームの窓（1 と 7）を 10 タイル（80 ドット。Lv の窓との あいだの 1 タイルと Lv の窓の 1 タイル目）に
    （タイルは 2 つで 使いまわしていた 0x61 から、この画面で だれも使わない BG0 の 0x300 から 20 まいに）、
    Lv の窓（2 と 8）を 右へ 1 タイル・はば 3 タイル（24 ドット）にする。ニックネームは x 6（はばが 74 ドットを
    こえたら x = 80 − はば。10 文字で 0）。Lv は「Lv」と 数を あわせた 25 ドットを
    窓の 右に そろえる（0x8264070 の 28 → 25。3 けたで Lv が x 0、数の 右はしの あきの 1 列だけ 窓の外）。
  書きかえる所は、どれも v1.0.4 の元のバイト（r.src）を確かめてから書く。
"""
import struct
from asm import assemble

R = 0x08000000
NICK_PRINT, NICK_PRINT_END = 0x264314, 0x26434A
GET_FONT_TO_FIT = 0x27592C       # GetFontIdToFit(str, fontId, letterSpacing, width)
GET_STRING_WIDTH = 0x275224      # GetStringWidth(fontId, str, letterSpacing)
ADD_TEXT_PRINTER = 0x1B0400      # (windowId, fontId, x, y, [sp] letterSpacing, lineSpacing, color, speed, str)
COLOR = 0x08FAD18F
WIN_TEMPLATES = (0xFAD3AC, 0xFAD3DC)     # 窓 1・7（ニックネーム）。その つぎが 窓 2・8（Lv）
NEW_BASE = 0x300                 # 20 まい（この画面の BG0 は 0x1〜0x130 と はい/いいえ の 0x221〜0x234）


def patch(r):
    src = r.src
    # --- 窓 1・7：はば 8 → 10、タイル 0x61 → 0x300。窓 2・8：左 +1、はば 4 → 3
    for a in WIN_TEMPLATES:
        e = bytes(src[a:a + 8])
        assert e[0] == 0 and e[3:6] == bytes([8, 2, 1]) and struct.unpack_from('<H', e, 6)[0] == 0x61, (hex(a), e.hex())
        r.put(a + 3, b'\x0a', b'\x08')
        r.put(a + 6, struct.pack('<H', NEW_BASE), struct.pack('<H', 0x61))
        lv = bytes(src[a + 8:a + 16])
        assert lv[0] == 0 and lv[1] == e[1] + 9 and lv[3:6] == bytes([4, 2, 1]), (hex(a + 8), lv.hex())
        r.put(a + 9, bytes([lv[1] + 1, lv[2], 3]), lv[1:4])
    # --- Lv：「Lv」と 数の はばを 28 でなく 25 から ひいた所に書く（0x8264070 movs r5,#0x1c。3 けたで Lv が x 0、
    #   数が 10〜24。数の 右はしの あきの 1 列だけが 24 ドットの 窓の外）
    r.put(0x264070, b'\x19\x25', b'\x1c\x25')
    # --- ニックネームを書く所（r4 ＝ パネルの入れ物へのポインタ、r6 ＝ 窓の番号。0x826434A から つづき）
    old = bytes.fromhex('194b9c462068 3a2300220c21 6044 11f003fb'
                        '154a 9446 2368 6344 0493 ff21 0023 124a 0140 0393 3000 0292 0193 0622 0093 0133'
                        '4cf75bf8'.replace(' ', ''))
    assert bytes(src[NICK_PRINT:NICK_PRINT_END]) == old, bytes(src[NICK_PRINT:NICK_PRINT_END]).hex()
    assert struct.unpack_from('<II', src, 0x26437C) == (0x82C, COLOR)
    stub = r.add_code('''
        push {r6, r7}
        ldr r0, [r4]
        ldr r1, =0x82C
        adds r0, r0, r1
        movs r1, #12
        movs r2, #0
        movs r3, #0x3A
        ldr r7, =0x%X
        bl 8f
        lsls r7, r0, #24
        lsrs r7, r7, #24
        ldr r1, [r4]
        ldr r0, =0x82C
        adds r1, r1, r0
        movs r0, r7
        movs r2, #0
        ldr r3, =0x%X
        bl 9f
        movs r2, #80
        subs r2, r2, r0
        bpl 2f
        movs r2, #0
    2:
        cmp r2, #6
        bls 1f
        movs r2, #6
    1:
        movs r1, #0
        str r1, [sp]
        movs r1, #0
        str r1, [sp, #4]
        ldr r1, =0x%X
        str r1, [sp, #8]
        movs r1, #0
        str r1, [sp, #12]
        ldr r1, [r4]
        ldr r0, =0x82C
        adds r1, r1, r0
        str r1, [sp, #16]
        movs r0, r6
        movs r1, r7
        movs r3, #1
        ldr r7, =0x%X
        bl 8f
        pop {r6, r7}
        ldr r3, =0x%X
        bx r3
    8:
        bx r7
    9:
        bx r3
        .ltorg
    ''' % (R + GET_FONT_TO_FIT + 1, R + GET_STRING_WIDTH + 1, COLOR, R + ADD_TEXT_PRINTER + 1, R + NICK_PRINT_END + 1))
    jump = assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + stub + 1), NICK_PRINT)
    r.put(NICK_PRINT, jump + assemble('nop\n' * ((NICK_PRINT_END - NICK_PRINT - len(jump)) // 2), NICK_PRINT + len(jump)), old)
    return 1
