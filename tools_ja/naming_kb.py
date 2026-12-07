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


def patch(r, alloc_data):
    """r：build.Rom、alloc_data(bytes) → ROM オフセット"""
    KB_BASE = 0xFBC414
    chars = b''.join(row_bytes(ROWS[p][y]) for p in range(3) for y in range(4))
    assert len(chars) == 3 * 4 * COLS
    chars_at = alloc_data(chars)
    xpos_at = alloc_data(bytes(XPOS * 3))
    conv_at = alloc_data(tables())
    # 列の数（sPageColumnCounts）
    r.put(0xFBC254, bytes([COLS] * 3), bytes([8, 8, 6]))
    # キーの表示の文字列（sNamingScreenKeyboardText[3][4]）
    for p in range(3):
        for y in range(4):
            t = alloc_data(row_text(ROWS[p][y]) + b'\xff')
            struct.pack_into('<I', r.d, KB_BASE + 0x70 + (p * 4 + y) * 4, 0x08000000 + t)
    # 上の帯の説明（{DPAD}Move {A}OK {B}Back）。ポインタは 0x1E6AB8 の1か所
    t = alloc_data(enc('{F8 0C}いどう {F8 00}けってい {F8 01}もどる  ÖÜ だくてん') + b'\xff')
    r.put(0x1E6AB8, struct.pack('<I', 0x08000000 + t), struct.pack('<I', 0x08FBC8A4))
    # 押したキーの文字：sKeyboardChars の場所と、(ページ*4+行)*8 → *16
    struct.pack_into('<I', r.d, 0x1E5290, 0x08000000 + chars_at)
    r.put(0x1E5104, b'\x09\x01', b'\xc9\x00')           # lsls r1,r1,#3 → #4
    stub = r.add_code('''
        ldrb r1, [r3, #1]
        ldrb r6, [r2, r6]
        cmp r6, #0xF2
        beq 1f
        cmp r6, #0xF3
        beq 1f
        cmp r1, #0
        beq 3f
        ldr r7, =0x081E5113
        bx r7
    3:  ldr r7, =0x081E524B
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
    6:  ldr r7, =0x081E5139
        bx r7
        .ltorg
    ''' % (0x08000000 + conv_at))
    r.put(0x1E5108, assemble_hook(stub), bytes.fromhex('5978965d002900d1'))
    # 大文字のページで1文字目を入れたら小文字のページへ切りかえる処理を止める（日本語では要らない）
    #   （SwapKeyboardToLowerAfterFirstCapitalLetter の中の MainState_StartPageSwap の呼び出しを消す）
    r.put(0x1E5220, b'\xc0\x46\xc0\x46', bytes.fromhex('16f108f9'))
    # カーソルの位置（SetCursorPos）を作り直す：sPageColumnXPos[id][x] を新しい表から
    f = r.add_code('''
        push {r4, r5, r6, lr}
        ldr r3, =0x020255CC
        ldr r2, [r3]
        ldr r3, =0x1E23
        ldrb r5, [r2, r3]
        ldr r4, =0x1E22
        ldrb r2, [r2, r4]
        ldr r3, =0x08FBC214
        movs r4, r3
        adds r4, #0x44
        ldrb r2, [r4, r2]
        movs r4, #0x40
        adds r6, r3, r2
        ldrb r6, [r6, r4]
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
        ldr r3, =0x02004420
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
    ''' % (0x08000000 + xpos_at))
    from asm import assemble
    r.put(0x1E3AA8, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (0x08000000 + f + 1), 0x1E3AA8),
          bytes.fromhex('70b5144b1a68144b'))


def assemble_hook(stub):
    from asm import assemble
    return assemble('ldr r7, [pc, #0]\nbx r7\n.word 0x%X' % (0x08000000 + stub + 1), 0x1E5108)
