"""のこりの こまかい直し（はじめの ボックスの名前・たたかいの じょうほうの画面の「+」）。場所は Journey v1.0.4。

  build.py から  final_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（misc_fixes の あと、ROM を書き出す前）。

  1. はじめから あそぶと ボックスの名前が「Box1」〜「Box14」になる
     （0x81FED44 の ResetPokemonStorageSystem：StringCopy(名前, 0x8F77AB4「Box」) のあとに 数。
       「Box」は 0x81FEDE0 の 定数で 指している（ほかに 指している所は ない））
     → 0x81FEDE0 を 新しく置いた「ボックス」に
  2. たたかいの じょうほうの画面の「+」（2E ＝ 日本語の字で「ん」）→ 日本語の字の ＋（F9 04、2 バイト）
     a・b. のうりょくの 段階「+2」（0x8086476 からの、段階が プラスの ときだけの ところ）
        わく（r11）の +0x18 に「+」、+0x19 から 数（ConvertIntToDecimalStringN、0x823FA4C）、
        +0x9F に 色の番号 2。そのあと 名前を 0x203BF54 に写し（StringCopy、0x823F938）、
        gStringVar1（0x203BE54）に「+」、0x203BE55 から 数
        → この ところ（0x8086476〜0x80864B1）を まるごと あき領域の プログラムにして、
          「+」の かわりに F9 04 を書き、数を 1 バイト うしろから書く
     c. きゅうしょ の 段階「+1」（0x8087604：わくの +0x18 に「+」、+0x19 から 数）
     わくの +0x18〜+0x2B は 20 バイトの文の場所
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000
CONV = 0x0823FA4C          # ConvertIntToDecimalStringN
STRCPY = 0x0823F938        # StringCopy（写した文の FF の場所を返す）


def patch(r, enc, alloc_raw, tw):
    from asm import assemble
    src = r.src
    n = 0
    skipped = []

    def same(off, b):
        return bytes(src[off:off + len(b)]) == b and bytes(r.d[off:off + len(b)]) == b

    # ---------------------------------------------------------------- 1. ボックスの名前
    BOX_LIT, BOX_EN = 0x1FEDE0, 0xF77AB4
    #   0x81FED72 ldr r7,=「Box」 ; ldr r0,[r6] ; movs r1,r7 ; adds r0,r0,r5 ; bl StringCopy ; movs r1,r4 ; movs r3,#2 …
    if same(BOX_LIT, struct.pack('<I', R + BOX_EN)) and same(BOX_EN, enc('Box') + b'\xff') \
            and same(0x1FED72, bytes.fromhex('1b4f30683900')) and src.count(struct.pack('<I', R + BOX_EN)) == 1:
        r.put(BOX_LIT, struct.pack('<I', R + tw.alloc(enc('ボックス'))))
        n += 1
    else:
        skipped.append('%07X box name' % BOX_LIT)

    # ---------------------------------------------------------------- 2a・2b. 段階「+2」（わく と gStringVar1）
    #   0x8086524 adds r0,#0x19（r0 ＝ わく＋0x19）; cmp r7,#0 ; bgt 0x8086476（プラス）
    #   0x8086476 movs r3,#0x2E ; mov r10,r3 ; … ; strb（わく+0x18 に「+」）; … ; strb（わく+0x9F に 2）;
    #             bl ConvertInt(r0, r8, 0, 2) ; movs r7,#0xFF ; strb r7,[r0] ;
    #             ldr r0,=0x203BF54 ; mov r1,r9 ; bl StringCopy ;
    #             ldr r3,[sp,#0x14]（＝0x203BE54）; strb「+」; ldr r0,=0x203BE55 ; bl ConvertInt(r0, r8, 0, 2) ;
    #             strb r7,[r0] ; 0x80864B2 へ（ここから先は マイナスの ところと 同じ）
    A, A_END = 0x86476, 0x864B2
    A_EN = bytes.fromhex('2e239a465b46524659461a769f232c3aca5400229d3b4146b9f1ddfa'
                         'ff27494607706248b9f14dfa5246059b41461a70604802230022b9f1cefa0770')
    assert len(A_EN) == A_END - A
    lits_ok = (struct.unpack_from('<I', src, 0x86620)[0] == 0x0203BE54 and          # [sp,#0x14]
               struct.unpack_from('<I', src, 0x86624)[0] == 0x0203BF54 and
               struct.unpack_from('<I', src, 0x86628)[0] == 0x0203BE55 and
               src[0x86524:0x8652A] == bytes.fromhex('1930002fa5dc'))           # adds r0,#0x19 ; cmp r7,#0 ; bgt
    if lits_ok and same(A, A_EN):
        stub = r.add_code('''
            mov r3, r11                 @ わく
            movs r2, #0xF9
            strb r2, [r3, #0x18]
            movs r2, #4
            strb r2, [r3, #0x19]
            movs r2, #2
            movs r1, #0x9F
            strb r2, [r3, r1]
            adds r0, #1                 @ わく＋0x1A
            mov r1, r8
            movs r2, #0
            movs r3, #2
            ldr r7, =0x%X
            bl 9f
            movs r7, #0xFF
            strb r7, [r0]
            mov r1, r9
            ldr r0, =0x0203BF54
            ldr r7, =0x%X
            bl 9f
            ldr r3, [sp, #0x14]         @ gStringVar1
            movs r2, #0xF9
            strb r2, [r3]
            movs r2, #4
            strb r2, [r3, #1]
            adds r0, r3, #2
            mov r1, r8
            movs r2, #0
            movs r3, #2
            ldr r7, =0x%X
            bl 9f
            movs r7, #0xFF
            strb r7, [r0]
            movs r3, #0x2E
            mov r10, r3
            ldr r3, =0x%X
            bx r3
        9:
            bx r7
            .ltorg
        ''' % (CONV + 1, STRCPY + 1, CONV + 1, R + A_END + 1))
        #   0x8086476 は 4 の倍数でないので、ldr r3 の 定数は 0x808647C に置く
        assert A % 4 == 2
        jump = assemble('ldr r3, [pc, #4]\nbx r3\nnop\n.word 0x%X' % (R + stub + 1), A)
        assert len(jump) == 10
        r.put(A, jump + assemble('nop\n' * ((A_END - A - len(jump)) // 2), A + len(jump)))
        n += 1
    else:
        skipped.append('%07X stage' % A)

    # ---------------------------------------------------------------- 2c. きゅうしょの 段階
    #   0x8087604  movs r3,#0x2E ; movs r5,r0 ; strb r3,[r0,#0x18] ; movs r2,#0 ; subs r3,#0x2C ; mov r1,r9 ;
    #              adds r0,#0x19 ; bl ConvertIntToDecimalStringN ; 0x8087616 へ
    C, C_END = 0x87604, 0x87616
    C_EN = bytes.fromhex('2e230500037600222c3b49461930')
    if same(C, C_EN) and same(C + len(C_EN), bytes.fromhex('b8f11bfa')):
        stub = r.add_code('''
            movs r5, r0
            movs r3, #0xF9
            strb r3, [r0, #0x18]
            movs r3, #4
            strb r3, [r0, #0x19]
            adds r0, #0x1A
            mov r1, r9
            ldr r3, =0x%X
            mov lr, r3
            ldr r3, =0x%X
            mov r12, r3
            movs r2, #0
            movs r3, #2
            bx r12
            .ltorg
        ''' % (R + C_END + 1, CONV + 1))
        jump = assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + stub + 1), C)
        r.put(C, jump + assemble('nop\n' * ((C_END - C - len(jump)) // 2), C + len(jump)))
        n += 1
    else:
        skipped.append('%07X crit stage' % C)

    if skipped:
        print('final_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
