"""のこりの こまかい直し（はじめの ボックスの名前・たたかいの じょうほうの画面の「+」）。

  build.py から  final_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（misc_fixes の あと、ROM を書き出す前）。

  1. はじめから あそぶと ボックスの名前が「Box1」〜「Box14」になる
     （0x8222A40 の ResetPokemonStorageSystem：1 字目「B」を movs r3,#0xBC で書き、
       2 字目からは 0x8222AEC の値（0x0904B2A8）＋0x65 の「ox」を写して、そのあと 数）
     → 1 字目を「ボ」、2 字目からを 新しく置いた「ックス」に（0x8222AEC を「ックス」−0x65 に）
  2. たたかいの じょうほうの画面の「+」（2E ＝ 日本語の字で「ん」）→ 日本語の字の ＋（F9 04、2 バイト）
     a. のうりょくの 段階「+2」（0x80983B0：わくの +0x18 に「+」、+0x19 から 数）
     b. 同じ 段階の文（0x8098400：gStringVar1（0x2003CB8）に「+」、0x2003CB9 から 数）
     c. きゅうしょ の 段階「+1」（0x8099550：わくの +0x18 に「+」、+0x19 から 数）
     どれも F9 04 を書き、数を 1 バイト うしろから書く（わくの +0x18〜+0x2B は 20 バイトの文の場所）
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000
CONV = 0x0826DFBC          # ConvertIntToDecimalStringN


def patch(r, enc, alloc_raw, tw):
    from asm import assemble
    src = r.src
    n = 0
    skipped = []

    def same(off, b):
        return bytes(src[off:off + len(b)]) == b and bytes(r.d[off:off + len(b)]) == b

    # ---------------------------------------------------------------- 1. ボックスの名前
    if same(0x222A76, b'\xbc\x23') and same(0x222AEC, struct.pack('<I', 0x0904B2A8)) \
            and same(0x104B30C, enc('Box') + b'\xff'):
        jp = enc('ボックス')
        rest = tw.alloc(jp[1:])
        r.put(0x222A76, bytes([jp[0], 0x23]))                       # movs r3,#ボ
        r.put(0x222AEC, struct.pack('<I', R + rest - 0x65))
        n += 1
    else:
        skipped.append('222A76 box name')

    # ---------------------------------------------------------------- 2a. 段階「+2」（わく）
    #   0x80983B0  adds r0,#0x19 ; mov r3,r8 は前 ; cmp r3,#0 ; bgt ; b 0x8098A08（負）; movs r3,#0x2E ; movs r2,#2
    #   0x80983BC から（負の道も ここへ もどる）ldr r1,[sp,#8] ; strb r3,[r1,#0x18] ; movs r3,#0x9F ; strb r2,[r1,r3]
    A = 0x983B0
    A_EN = bytes.fromhex('1930002b00dc27e32e230222')
    if same(A, A_EN) and same(0x983BC, bytes.fromhex('02990b769f23ca54')) and same(0x98A08, bytes.fromhex('ae230122d6e4')):
        stub = r.add_code('''
            adds r0, #0x19
            mov r3, r8
            cmp r3, #0
            bgt 1f
            ldr r3, =0x08098A09
            bx r3
        1:
            ldr r1, [sp, #8]
            movs r3, #0xF9
            strb r3, [r1, #0x18]
            movs r3, #4
            strb r3, [r1, #0x19]
            adds r0, #1
            movs r2, #2
            movs r3, #0x9F
            strb r2, [r1, r3]
            ldr r3, =0x080983C5
            bx r3
            .ltorg
        ''')
        r.put(A, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X\nnop\nnop' % (R + stub + 1), A))
        n += 1
    else:
        skipped.append('%07X stage' % A)

    # ---------------------------------------------------------------- 2b. 段階の文（gStringVar1）
    #   0x8098400  movs r3,#0x2E ; ldr r2,[sp,#0x18] ; mov r1,r10 ; strb r3,[r2] ; ldr r0,=0x2003CB9 ; subs r3,#0x2C ;
    #              movs r2,#0 ; bl ConvertIntToDecimalStringN ; 0x8098412 へ
    B = 0x98400
    B_EN = bytes.fromhex('2e23069a51461370ae482c3b0022')
    if same(B, B_EN) and same(0x9840E, bytes.fromhex('d5f1d5fd')):
        stub = r.add_code('''
            ldr r2, [sp, #0x18]
            movs r3, #0xF9
            strb r3, [r2]
            movs r3, #4
            strb r3, [r2, #1]
            adds r0, r2, #2
            ldr r3, =0x08098413
            mov lr, r3
            ldr r3, =0x%X
            mov r12, r3
            mov r1, r10
            movs r2, #0
            movs r3, #2
            bx r12
            .ltorg
        ''' % (CONV + 1))
        r.put(B, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X\nnop\nnop\nnop\nnop\nnop' % (R + stub + 1), B))
        n += 1
    else:
        skipped.append('%07X stage text' % B)

    # ---------------------------------------------------------------- 2c. きゅうしょの 段階
    #   0x8099550  movs r3,#0x2E ; mov r8,r0 ; strb r3,[r0,#0x18] ; movs r2,#0 ; movs r1,r7 ; adds r0,#0x19 ;
    #              subs r3,#0x2C ; bl ConvertIntToDecimalStringN ; 0x8099562 へ
    C = 0x99550
    C_EN = bytes.fromhex('2e2380460376002239001930')
    if same(C, C_EN) and same(0x9955C, bytes.fromhex('2c3bd4f12dfd')):
        stub = r.add_code('''
            mov r8, r0
            movs r3, #0xF9
            strb r3, [r0, #0x18]
            movs r3, #4
            strb r3, [r0, #0x19]
            adds r0, #0x1A
            movs r1, r7
            ldr r3, =0x08099563
            mov lr, r3
            ldr r3, =0x%X
            mov r12, r3
            movs r2, #0
            movs r3, #2
            bx r12
            .ltorg
        ''' % (CONV + 1))
        r.put(C, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X\nnop\nnop\nnop\nnop\nnop' % (R + stub + 1), C))
        n += 1
    else:
        skipped.append('%07X crit stage' % C)

    if skipped:
        print('final_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
