# 名前入力の画面を日本語のキーボード（16列×4行、ひらがな・カタカナ・英数字）にする
# HeartSoul-JP の src/naming_screen.c と同じ並び。゛（Ö=F2）゜（Ü=F3）のキーで直前の文字を変える
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc

COLS = 16
XPOS = [0, 8, 16, 24, 32, 46, 54, 62, 70, 78, 92, 100, 108, 116, 124, 133]
ROWS = {   # Journey のページ番号：0 = lower、1 = UPPER（最初のページ）、2 = others
    1: ['あいうえおなにぬねのやゆよ！？ ', 'かきくけこはひふへほわをんÖÜ ', 'さしすせそまみむめもゃゅょっー ', 'たちつてとらりるれろぁぃぅぇぉ '],
    0: ['アイウエオナニヌネノヤユヨ！？ ', 'カキクケコハヒフヘホワヲンÖÜ ', 'サシスセソマミムメモャュョッー ', 'タチツテトラリルレロァィゥェォ '],
    2: ['ABCDEFGHIJKLMNO ', 'PQRSTUVWXYZ・…ー. ', '0123456789！？♂♀/ ', '「」『』×:' + ' ' * 10],
}
# 濁点・半濁点（HeartSoul-JP の表と同じ）
DAK = [(0x06, 0x37), (0x07, 0x38), (0x08, 0x39), (0x09, 0x3A), (0x0A, 0x3B), (0x0B, 0x3C), (0x0C, 0x3D), (0x0D, 0x3E),
       (0x0E, 0x3F), (0x0F, 0x40), (0x10, 0x41), (0x11, 0x42), (0x12, 0x43), (0x13, 0x44), (0x14, 0x45), (0x1A, 0x46),
       (0x1B, 0x47), (0x1C, 0x48), (0x1D, 0x49), (0x1E, 0x4A), (0x56, 0x87), (0x57, 0x88), (0x58, 0x89), (0x59, 0x8A),
       (0x5A, 0x8B), (0x5B, 0x8C), (0x5C, 0x8D), (0x5D, 0x8E), (0x5E, 0x8F), (0x5F, 0x90), (0x60, 0x91), (0x61, 0x92),
       (0x62, 0x93), (0x63, 0x94), (0x64, 0x95), (0x6A, 0x96), (0x6B, 0x97), (0x6C, 0x98), (0x6D, 0x99), (0x6E, 0x9A),
       (0x53, 0xF1)]
HANDAK = [(0x1A, 0x4B), (0x1B, 0x4C), (0x1C, 0x4D), (0x1D, 0x4E), (0x1E, 0x4F), (0x6A, 0x9B), (0x6B, 0x9C), (0x6C, 0x9D),
          (0x6D, 0x9E), (0x6E, 0x9F)]


def tables():
    dak = list(range(256))
    han = list(range(256))
    for a, b in DAK:
        dak[a], dak[b] = b, a
    hd = dict(DAK)
    for a, b in HANDAK:
        han[a], han[b] = b, a
        han[hd[a]] = b          # ば → ぱ
        dak[b] = hd[a]          # ぱ → ば
    return bytes(dak) + bytes(han)


def row_bytes(row):
    return bytes(enc(c) [0] if c != ' ' else 0x00 for c in row)


def row_text(row):
    """キーの表示用。FC 11 n（n ドット空ける）で XPOS の位置に置く"""
    out = bytearray(b'\xfc\x11\x0b')
    x = 0
    for i, c in enumerate(row):
        gap = XPOS[i] - x
        if gap > 0:
            out += bytes([0xFC, 0x11, gap])
        out += enc(c) if c != ' ' else b'\xfc\x11\x08'
        x = XPOS[i] + 8
    return bytes(out)


# ---------------------------------------------------------------- Journey v1.0.4 の場所
#   naming_screen.c のデータ（v1.0.4 では 0x89818B8 を もとに +0x10・+0x14・+0x18 で読む）
TBL = 0x9818B8              # +0x10 sPageToKeyboardId[3]（02 01 00）、+0x14 sPageColumnCounts[3]（08 08 06）、+0x18 sPageColumnXPos
COL_COUNTS = TBL + 0x14     # 0x9818CC
KB_CHARS = 0x981C30         # sKeyboardChars[3][4][8]
KB_TEXT = 0x981964          # sNamingScreenKeyboardText[3][4]（12 のポインタ）
NAMING_PTR = 0x020356B0     # sNamingScreen（v1.0.1 では 0x020255CC）
GSPRITES = 0x02039FF0       # gSprites（v1.0.1 では 0x02004420）
#   キーを押したとき（v1.0.4 の 0x81BFB64 の関数）：
#     0x81BFBB0 ldr r1,=sKeyboardChars（定数 0x1BFCF4）; 0x81BFBB2 lsls r3,r3,#3（(keyboardId*4+y)*8）;
#     0x81BFBB4 adds r3,r1 ; ldrb r6,[r3,r2] ; 0x81BFBB8 ldr r3,=0x1E10 ; ldr r3,[r0,r3] ; ldrb r1,[r3,#1] ; cmp r1,#0
#     0x81BFBC0 beq 0x81BFCB0（maxChars が 0）; 0x81BFBC2 は 空いている所をさがす ; 0x81BFBE8 bl 0x81BEC3C（字を描きなおす）
CHARS_LIT = 0x1BFCF4
SHIFT_AT = 0x1BFBB2
KEY_HOOK = 0x1BFBB8
KEY_HOOK_EN = bytes.fromhex('4f4bc35859780029')
KEY_CONT, KEY_ZERO, KEY_REDRAW = 0x081BFBC3, 0x081BFCB1, 0x081BFBE9
#   SwapKeyboardToLowerAfterFirstCapitalLetter の中の MainState_StartPageSwap（0x81BF4BC）の呼び出し
PAGE_SWAP_CALL = 0x1BFCA0
#   SetCursorPos（0x81BE5AC）
SET_CURSOR = 0x1BE5AC
SET_CURSOR_EN = bytes.fromhex('70b5124b124c1a68')
#   上の帯の説明「{DPAD}Move {A}OK {B}Back」（0x981CAC）。v1.0.4 では ポインタがなく、0x81BFF98 で
#   r4 = 0x8981C38 にして 0x81BFFBE で adds r4,#0x74 として指す。0x1BFFBC〜 を はさんで 新しい文を わたす
BAR_HOOK = 0x1BFFBC
BAR_HOOK_EN = bytes.fromhex('2b687434985d0294')   # ldr r3,[r5] ; adds r4,#0x74 ; ldrb r0,[r3,r6] ; str r4,[sp,#8]
BAR_EN_TEXT = 0x981CAC


def hook8(r, off, expect, reg, stub_src):
    """off（4 の倍数）の 8 バイト（expect）を「ldr reg,[pc,#0] ; bx reg ; .word stub」にする"""
    from asm import assemble
    assert off % 4 == 0 and len(expect) == 8
    stub = r.add_code(stub_src)
    r.put(off, assemble('ldr %s, [pc, #0]\nbx %s\n.word 0x%X' % (reg, reg, 0x08000000 + stub + 1), off), expect)


def patch(r, alloc_data):
    """r：build.Rom、alloc_data(bytes) → ROM オフセット"""
    from asm import assemble
    src = r.src
    # 英語版（v1.0.4）の中身を確かめる
    assert bytes(src[COL_COUNTS:COL_COUNTS + 3]) == bytes([8, 8, 6]), 'naming_kb: 列の数'
    assert bytes(src[KB_CHARS:KB_CHARS + 8]) == enc('abcdef') + b'\x00' + enc('.'), 'naming_kb: キーの字'
    assert struct.unpack_from('<I', src, CHARS_LIT)[0] == 0x08000000 + KB_CHARS, 'naming_kb: キーの字の定数'
    assert struct.unpack_from('<I', src, KB_TEXT)[0] - 0x08000000 == 0xFB54D4, 'naming_kb: キーの表示の表'
    assert bytes(src[BAR_EN_TEXT:BAR_EN_TEXT + 3]) == b'\xf8\x0c' + enc('M'), 'naming_kb: 上の帯'
    chars = b''.join(row_bytes(ROWS[p][y]) for p in range(3) for y in range(4))
    assert len(chars) == 3 * 4 * COLS
    chars_at = alloc_data(chars)
    xpos_at = alloc_data(bytes(XPOS * 3))
    conv_at = alloc_data(tables())
    # 列の数（sPageColumnCounts）
    r.put(COL_COUNTS, bytes([COLS] * 3), bytes([8, 8, 6]))
    # キーの表示の文字列（sNamingScreenKeyboardText[3][4]）
    for p in range(3):
        for y in range(4):
            t = alloc_data(row_text(ROWS[p][y]) + b'\xff')
            struct.pack_into('<I', r.d, KB_TEXT + (p * 4 + y) * 4, 0x08000000 + t)
    # 上の帯の説明（{DPAD}Move {A}OK {B}Back）
    t = alloc_data(enc('{F8 0C}いどう {F8 00}けってい {F8 01}もどる  ÖÜ だくてん') + b'\xff')
    hook8(r, BAR_HOOK, BAR_HOOK_EN, 'r3', '''
        ldr r3, [r5]
        ldrb r0, [r3, r6]
        ldr r4, =0x%X
        str r4, [sp, #8]
        ldr r3, =0x%X
        bx r3
        .ltorg
    ''' % (0x08000000 + t, 0x08000000 + BAR_HOOK + 8 + 1))
    # 押したキーの文字：sKeyboardChars の場所と、(keyboardId*4+行)*8 → *16
    r.put(CHARS_LIT, struct.pack('<I', 0x08000000 + chars_at), struct.pack('<I', 0x08000000 + KB_CHARS))
    r.put(SHIFT_AT, assemble('lsls r3, r3, #4', SHIFT_AT), b'\xdb\x00')
    #   ゛（F2）・゜（F3）のキーは、字を足さずに さいごの字を かえる
    hook8(r, KEY_HOOK, KEY_HOOK_EN, 'r7', '''
        ldr r3, =0x1E10
        ldr r3, [r0, r3]
        ldrb r1, [r3, #1]
        cmp r6, #0xF2
        beq 1f
        cmp r6, #0xF3
        beq 1f
        cmp r1, #0
        beq 3f
        ldr r7, =0x%X
        bx r7
    3:  ldr r7, =0x%X
        bx r7
    1:  ldr r2, =0x1800
        adds r2, r0, r2
        movs r3, #0
    4:  ldrb r1, [r2, r3]
        cmp r1, #0xFF
        beq 5f
        adds r3, #1
        cmp r3, #16
        blt 4b
    5:  cmp r3, #0
        beq 6f
        subs r3, #1
        ldrb r1, [r2, r3]
        ldr r7, =0x%X
        cmp r6, #0xF2
        beq 7f
        adds r7, #0x80
        adds r7, #0x80
    7:  ldrb r1, [r7, r1]
        strb r1, [r2, r3]
    6:  ldr r7, =0x%X
        bx r7
        .ltorg
    ''' % (KEY_CONT, KEY_ZERO, 0x08000000 + conv_at, KEY_REDRAW))
    # 大文字のページで1文字目を入れたら小文字のページへ切りかえる処理を止める（日本語では要らない）
    #   （SwapKeyboardToLowerAfterFirstCapitalLetter の中の MainState_StartPageSwap の呼び出しを消す）
    r.put(PAGE_SWAP_CALL, b'\xc0\x46\xc0\x46', bytes.fromhex('fff70cfc'))
    # カーソルの位置（SetCursorPos）を作り直す：sPageColumnXPos[id][x] を新しい表から
    f = r.add_code('''
        push {r4, r5, r6, lr}
        ldr r3, =0x%X
        ldr r2, [r3]
        ldr r3, =0x1E23
        ldrb r5, [r2, r3]
        ldr r4, =0x1E22
        ldrb r2, [r2, r4]
        ldr r3, =0x%X
        adds r4, r3, r2
        ldrb r2, [r4, #0x10]
        adds r6, r3, r2
        ldrb r6, [r6, #0x14]
        movs r4, #0
        cmp r0, r6
        bge 1f
        ldr r3, =0x%X
        lsls r2, r2, #4
        adds r3, r3, r2
        ldrb r4, [r3, r0]
        adds r4, #0x26
    1:  lsls r2, r5, #4
        adds r2, r2, r5
        ldr r3, =0x%X
        lsls r2, r2, #2
        adds r3, r3, r2
        lsls r2, r1, #4
        adds r2, #0x58
        strh r2, [r3, #0x22]
        ldrh r2, [r3, #0x2e]
        strh r2, [r3, #0x32]
        ldrh r2, [r3, #0x30]
        strh r4, [r3, #0x20]
        strh r2, [r3, #0x34]
        strh r0, [r3, #0x2e]
        strh r1, [r3, #0x30]
        pop {r4, r5, r6}
        pop {r0}
        bx r0
        .ltorg
    ''' % (NAMING_PTR, 0x08000000 + TBL, 0x08000000 + xpos_at, GSPRITES))
    r.put(SET_CURSOR, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (0x08000000 + f + 1), SET_CURSOR),
          SET_CURSOR_EN)
