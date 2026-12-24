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
  3. ずかんの「のうりょく」の わざの一覧：v1.0.4 は Journey の ルールのとき Journey の わざの表（0x8191984 など。
     フシギダネは タマゴ 15・レベル 14・わざマシンなど 87 ＝ 116）を出す。v1.0.5 は Journey の ルールでも
     ポケモンの もとの表（gSpeciesInfo の +0x94・+0x98・+0x9C。フシギダネ 15＋50＋16 ＝ 81）を読む
     （英語 v1.0.5 で ずかんを ひらいたとき 読まれる所を しらべた）。
     ずかんの 7 か所の 呼び出し（数える所 0x81E4B64・0x81E4B8A・0x81E4BB0、1 つずつ とりだす所 0x81E03C2・
     0x81E03CC・0x81E03D6、レベルの 表示 0x81E351A）を、Journey の表を 見ない 同じ関数に かえる
英語版と同じ中身か（r.src と いまの r.d）を確かめてから書く。
"""
import struct

R = 0x08000000
GET_RULE = 0x081932B0       # ルールの値（0x3F：ひとや レシピの バッジの じょうけんを なくす）
FLAG_GET = 0x081391F0
SANITIZE = 0x081EA818       # SanitizeSpeciesId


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

    # ---------------------------------------------------------------- 3. ずかんの わざの一覧（もとの表）
    SPECIES = 0x9C5278          # gSpeciesInfo（0x108 バイトおき）
    getters = {}
    for name, field, fallback, orig in (('lv', 0x94, 0x9C522C, 0x1ECD10), ('teach', 0x98, 0x9C5234, 0x1ECD4C),
                                        ('egg', 0x9C, 0x9C5238, 0x1ECD88)):
        # もとの関数の 定数（表の頭・ない ときの表）が 同じか
        assert struct.unpack_from('<II', src, orig + 0x34) == (R + SPECIES + field, R + fallback), name
        getters[orig] = r.add_code('''
            push {r4, lr}
            lsls r0, r0, #16
            lsrs r0, r0, #16
            ldr r3, =0x%X
            bl 9f
            lsls r3, r0, #5
            adds r3, r3, r0
            lsls r3, r3, #3
            ldr r2, =0x%X
            ldr r0, [r3, r2]
            cmp r0, #0
            bne 1f
            ldr r0, =0x%X
        1:
            pop {r4}
            pop {r1}
            bx r1
        9:
            bx r3
            .ltorg
        ''' % (SANITIZE + 1, R + SPECIES + field, R + fallback))

    def bl_target(a):
        h1, h2 = struct.unpack_from('<HH', src, a)
        assert h1 >> 11 == 0x1E and h2 >> 11 == 0x1F, hex(a)
        o = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
        if o & 0x400000:
            o -= 0x800000
        return a + 4 + o
    for at in (0x1E4B64, 0x1E4B8A, 0x1E4BB0, 0x1E03C2, 0x1E03CC, 0x1E03D6, 0x1E351A):
        t = bl_target(at)
        r.long_bl(at, getters[t], bytes(src[at:at + 4]))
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
