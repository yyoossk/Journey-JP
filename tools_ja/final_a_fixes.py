"""最終チェック A の直し（work/final_a.md）。場所は Journey v1.0.4。

  build.py から  final_a_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（v1.0.5 の機能を足した あと）。

  1. ステータスの 1 ページ目「おや」の行：おやの なまえが 7 文字（主人公の なまえの さいだい）だと、
     日本語の字（1 字 10 ドット）で 70 ドット になり、IDNo の 5 けた（x 0x47 = 71）と くっつく
     （0x826E376 の関数：ConvertIntToDecimalStringN(ID, 2, 5) のあと AddTextPrinterParameterized(窓, 12, x 0x47, y 0x25)）
     → ID の x を 0x4C（76）に、窓の はばを 12 → 13 タイルに。5 けたの 右はしは 100（窓は 104 ドット）で、
       なまえとの あいだは 5 ドット
  2. ショップの バッジの じょうけん：v1.0.5 は「ひとや レシピや ショップは バッジを みない」ルール（ルール 0x3F）で
     ショップも バッジを みない（v1.0.5 0x81AFD90：ルールが オンなら バッジの数を 8 として 品の バッジの数と くらべる。
     「あたらしい しなものが はいった」の しらせ（v1.0.5 0x8252792）も ルールが オンなら しない）。
     v1.0.4 は ショップだけ いつも バッジを みる。
     a. 0x822FA1C（品を 売るか）：バッジを数える ところ（0x822FA4C〜0x822FA63）を、ルールが オンなら 8 にする
     b. 0x822FAB0（しなものが ふえたか）：はじめに ルールが オンなら 0 を かえす
  3. わざの表（レベルで おぼえる わざ・わざマシンなど・タマゴわざ）：v1.0.4 は Journey の ルールのとき
     Journey の わざの表（0x8191984・0x8191A30・0x8191A90 が ルールを 見て 0x891E078 などの 表を かえす。
     フシギダネは タマゴ 15・レベル 14・わざマシンなど 87 ＝ 116）を使う。v1.0.5 は この 表を なくし、
     ルールに かかわらず ポケモンの もとの表（gSpeciesInfo の +0x94・+0x98・+0x9C。フシギダネ 15＋50＋16 ＝ 81）
     だけを 読む（英語 v1.0.5 の GiveBoxMonInitialMoveset 0x8211004 などは +0x94 を じかに 読む）。
     v1.0.2 までは ずかんの 7 か所だけを もとの表に かえていたので、ずかんと ちがう わざを おぼえた
     （ニドラン♀・♂ が どろかけ を もつ・どくばり を もたない、コリンクが でんきショック を おぼえない。v1.0.3 で 直す）
     → Journey の表を 呼ぶ 9 か所（とりだす 関数 3 つ 0x81ECD30・0x81ECD6C・0x81ECDA8 と、関数の 中に
       うめこまれた 6 か所：0x81EE01A MonTryLearningNewMoveEvolution・0x81EE0F2 GiveBoxMonDefaultMove・
       0x81EE248 MonTryLearningNewMoveAtLevel・0x81EE3DE GiveBoxMonInitialMoveset・0x81ED9C4 CanLearnTeachableMove・
       0x81ED968 SpeciesHasEggMove）の bl を、もとの表の ポインタ（r1）を
       そのまま かえす「movs r0, r1 ; nop」に かえる（ずかん・野生・トレーナー・レベルアップ・進化・おもいだし・
       わざマシン・タマゴ・そだてや など、わざの表を 使う 所が ぜんぶ v1.0.5 と おなじ 表に なる）
英語版と同じ中身か（r.src と いまの r.d）を確かめてから書く。
"""
import struct

R = 0x08000000
GET_RULE = 0x081932B0       # ルールの値（0x3F：ひとや レシピの バッジの じょうけんを なくす）
FLAG_GET = 0x081391F0


def patch(r, enc, alloc_raw, tw):
    from asm import assemble
    src = r.src
    n = 0

    def same(off, b):
        assert bytes(src[off:off + len(b)]) == b and bytes(r.d[off:off + len(b)]) == b, \
            ('final_a_fixes: 英語版と ちがう', hex(off), bytes(r.d[off:off + len(b)]).hex(), b.hex())

    # ---------------------------------------------------------------- 1. おやの ID の x
    same(0x26E39C, bytes.fromhex('029201930093'))       # str r2,[sp,#8] ; str r3,[sp,#4] ; str r3,[sp]
    r.put(0x26E3A2, b'\x4c\x22', b'\x47\x22')           # movs r2,#0x47 → #0x4C
    #   窓（0x8FB005C：BG0、左 7・上 3・はば 12・高さ 9、タイル 0xFA から）は 96 ドットで、ID を右へ よせると
    #   はみ出すので はばを 13（104 ドット）に。タイルは 0xFA＋117＝0x16F まで（BG0 の ほかの窓は 0x165 まで、
    #   BG2・BG3 は ちがう キャラの場所。右の 1 列 x 152〜159 は もとから 白い 下地）
    same(0xFB005C, bytes.fromhex('0007030c0902fa00'))
    r.put(0xFB005F, b'\x0d', b'\x0c')
    n += 1

    # ---------------------------------------------------------------- 1b. ステータスの 上の帯（ニックネームと Lv）
    #   窓 3（0x8FB02F4：左 15・上 1・はば 13・高さ 2、タイル 50 から）に ニックネーム（字体 12、x 6）と
    #   Lv（字体 8、x 0x4A）。日本語の字は 字体 12 で 10 ドットなので 7 文字で Lv に とどき、ニックネームの
    #   さいだい 10 文字（100 ドット）は Lv に 重なる。
    #   → 窓の はばを 15（画面の 右はしまで 120 ドット）にし（タイルは 50〜75 の あとが 窓 4 なので、
    #     あいている 0x170 から 30 まい に うつす。BG0 の ほかの窓は 0x16F まで）、Lv を x 0x56 に。
    #     ニックネームは 字体 12 で 72 ドットを こえるとき（8 文字から）だけ 8 ドットの 字体 7 で x 2 から書く
    #     （10 文字で 2〜81、Lv は 86〜）
    same(0xFB02F4, bytes.fromhex('000f010d02023200'))
    same(0xFB02FC, bytes.fromhex('0014120a02024c00'))
    r.put(0xFB02F7, b'\x0f', b'\x0d')
    r.put(0xFB02FA, struct.pack('<H', 0x170), struct.pack('<H', 50))
    same(0x26C618, bytes.fromhex('0320012301234a22'.replace('01230123', '0123')))
    r.put(0x26C61C, b'\x56\x22', b'\x4a\x22')
    NICK = 0x26C5EC          # movs r3,#1 ; movs r2,#6 ; movs r1,#0xC ; movs r0,#3 ; str…×5 ; bl AddTextPrinterParameterized
    same(NICK - 2, bytes.fromhex('464f012306220c2103200496039402970194009443f7fffe'))
    stub = r.add_code("""
        str r6, [sp, #0x10]
        str r4, [sp, #0xC]
        str r7, [sp, #0x8]
        str r4, [sp, #0x4]
        str r4, [sp]
        movs r0, #12
        movs r1, r6
        movs r2, #0
        ldr r3, =0x%X
        bl 9f
        movs r1, #12
        movs r2, #6
        cmp r0, #72
        bls 1f
        movs r1, #7
        movs r2, #2
    1:
        movs r0, #3
        movs r3, #1
        ldr r7, =0x%X
        mov r12, r7
        ldr r7, [sp, #0x8]
        ldr r3, =0x%X
        mov lr, r3
        movs r3, #1
        bx r12
    9:
        bx r3
        .ltorg
    """ % (0x08275225, 0x081B0401, R + NICK + 0x16 + 1))
    jump = assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + stub + 1), NICK)
    r.put(NICK, jump + assemble('nop\n' * ((0x16 - len(jump)) // 2), NICK + len(jump)))
    n += 1

    # ---------------------------------------------------------------- 2a. 品を 売るか（バッジの数）
    #   0x822FA48 movs r4,#0x82 ; mov r8,r3（品の バッジの数）; movs r5,#0 ; ldr r7,=0x828 ; lsls r4,#4 ;
    #   0x822FA52 ループ（FlagGet(0x820〜0x827) を r5 に たす）; 0x822FA64 cmp r8,r5 ; bhi 売らない
    A, A_END = 0x22FA4C, 0x22FA64
    same(0x22FA48, bytes.fromhex('8224984600251 74f2401200009f7ccfb431e984101342d18bc42f6d1a845'.replace(' ', '')))
    assert struct.unpack_from('<I', src, 0x22FAAC)[0] == 0x828
    stub = r.add_code('''
        movs r0, #0x3F
        ldr r3, =0x%X
        bl 9f
        movs r5, #8
        cmp r0, #0
        bne 2f
        movs r5, #0
        ldr r4, =0x820
    1:
        movs r0, r4
        ldr r3, =0x%X
        bl 9f
        subs r3, r0, #1
        sbcs r0, r3
        adds r4, #1
        adds r5, r5, r0
        ldr r3, =0x828
        cmp r4, r3
        bne 1b
    2:
        ldr r3, =0x%X
        bx r3
    9:
        bx r3
        .ltorg
    ''' % (GET_RULE + 1, FLAG_GET + 1, R + A_END + 1))
    jump = assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + stub + 1), A)
    r.put(A, jump + assemble('nop\n' * ((A_END - A - len(jump)) // 2), A + len(jump)))
    n += 1

    # ---------------------------------------------------------------- 2b. しなものが ふえたか
    #   0x822FAB0 push {r4-r7,lr} ; mov lr,r8 ; push {lr} ; movs r5,r0 ; movs r4,#0（0x822FAB8 から つづき）
    B = 0x22FAB0
    same(B, bytes.fromhex('f0b5c64600b50500'))
    r.hook(B, bytes.fromhex('f0b5c64600b50500'), '''
        push {r4, r5, r6, r7, lr}
        movs r4, r0
        movs r0, #0x3F
        ldr r3, =0x%X
        bl 9f
        cmp r0, #0
        beq 1f
        movs r0, #0
        pop {r4, r5, r6, r7}
        pop {r1}
        bx r1
    1:
        mov r3, r8
        push {r3}
        movs r5, r4
        ldr r3, =RET
    9:
        bx r3
        .ltorg
    ''' % (GET_RULE + 1))
    n += 1

    # ---------------------------------------------------------------- 3. わざの表は いつも もとの表（v1.0.5 と おなじ）
    SPECIES = 0x9C5278          # gSpeciesInfo（0x108 バイトおき）
    JOURNEY = {0x191984: 'lv', 0x191A30: 'teach', 0x191A90: 'egg'}

    def bl_target(a):
        h1, h2 = struct.unpack_from('<HH', src, a)
        assert h1 >> 11 == 0x1E and h2 >> 11 == 0x1F, hex(a)
        o = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
        if o & 0x400000:
            o -= 0x800000
        return a + 4 + o
    # もとの 関数（とりだす 関数）の 定数（表の頭・ない ときの表）が 同じか
    for field, fallback, orig in ((0x94, 0x9C522C, 0x1ECD10), (0x98, 0x9C5234, 0x1ECD4C), (0x9C, 0x9C5238, 0x1ECD88)):
        assert struct.unpack_from('<II', src, orig + 0x34) == (R + SPECIES + field, R + fallback), hex(orig)
    #  呼ぶ 所：(番地, 呼ぶ 表, その 前の r1 を 読む 命令)。r1 は gSpeciesInfo[種族] の 表の ポインタ
    for at, kind, prev in ((0x1ECD30, 'lv', '9958'), (0x1ECD6C, 'teach', '9958'), (0x1ECDA8, 'egg', '9958'),
                           (0x1EE01A, 'lv', '99583f0e'), (0x1EE0F2, 'lv', '9958'), (0x1EE248, 'lv', '1968'),
                           (0x1EE3DE, 'lv', '9958'), (0x1ED9C4, 'teach', '9958'), (0x1ED968, 'egg', '9958')):
        assert JOURNEY[bl_target(at)] == kind, hex(at)
        same(at - len(prev) // 2, bytes.fromhex(prev))
        r.put(at, bytes.fromhex('0800c046'), bytes(src[at:at + 4]))       # movs r0, r1 ; nop
        n += 1
    # ---------------------------------------------------------------- 4. ずかんの わざの一覧の わざマシンの なまえ
    #   0x81E3448 CopyItemName(わざマシンの道具, buf) のあと 窓 5 の x 0x76（画面の 右はしまで 26 ドット）に字体 0 で書く。
    #   英語は「TM45」で入るが、日本語は「わざマシン４５」で「わざマ」までしか 見えない
    #   → なまえの はじめの 数字より前（わざマシン・ひでんマシン）を けして 数だけにする（となりの 絵が わざマシン）
    TMN = 0x1E3448
    same(TMN - 4, bytes.fromhex('51463000'))
    copy_item_name = bl_target(TMN)
    assert copy_item_name == 0x18A0B0
    tmname = r.add_code("""
        push {r4, lr}
        movs r4, r1
        ldr r3, =0x%X
        bl 9f
        movs r0, r4
    1:
        ldrb r2, [r0]
        cmp r2, #0xFF
        beq 4f
        subs r2, #0xA1
        cmp r2, #9
        bls 2f
        adds r0, #1
        b 1b
    2:
        cmp r0, r4
        beq 4f
        movs r1, r4
    3:
        ldrb r2, [r0]
        strb r2, [r1]
        adds r0, #1
        adds r1, #1
        cmp r2, #0xFF
        bne 3b
    4:
        pop {r4}
        pop {r1}
        bx r1
    9:
        bx r3
        .ltorg
    """ % (R + copy_item_name + 1))
    r.long_bl(TMN, tmname, bytes(src[TMN:TMN + 4]))
    n += 1
    # ---------------------------------------------------------------- 5. キャラクターの なまえ「Leaf」
    #   英語の「Leaf」（キャラクターえらび 0x8457DAE・トレーナーの なまえの表 2 つ）は、名前の辞書で
    #   ポケモンの すがたの「Leaf」（はっぱ）に なっていた → リーフ（日本版ファイアレッドの 女の子）
    for a in (0x457DAE, 0x45AB14, 0x45CF81):
        assert bytes(src[a:a + 5]) == enc('Leaf', jp=False) + b'\xff' and bytes(r.d[a:a + 4]) == enc('はっぱ') + b'\xff', hex(a)
        r.put(a, enc('リーフ') + b'\xff\xff', enc('はっぱ') + b'\xff')
        n += 1
    return n
