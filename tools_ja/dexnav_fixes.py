"""ポケトレ（DexNav のレーダーの画面）と、たたかいの R の じょうほうの画面の直し。

  build.py から  dexnav_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（summary_fixes3 の あと、ROM を書き出す前）。

  A. ポケトレ
    1. 右の「もちもの SELECT List」：List を「リスト」に（「いちらん」は まど 7 に 入らない。下の 説明）
    2. レーダーの左右の「<」「>」（英語の字のコード 85・86 を日本語の字で描くので「ュ」「ョ」）→ 日本語の字の ← →（F9 02・F9 03）
    3. さがしている ときの上の帯：「Lv. 98」（34 AD ＝「ゃ。」）→ F9 05（日本語の字の Lv）。
       右上の 向きの やじるし（7B・7C・79・7A ＝ 日本語の字に ない）→ F9 02・F9 03・F9 00・F9 01。
       「Move: 」→「わざ:」、「Search Lv.」→「サーチレベル」
    4. 下の帯「Ⓐさがす Ⓡしるし Ⓑやめる」：右寄せ（0x74 − はば）で、日本語の空白（8 ドット）のぶん はばが 120 に なり、
       x が マイナス（0xFC）に なって Ⓐ が かくれていた → 空白の かわりに FC 11 04（4 ドット すすめる）
  B. たたかいの じょうほうの画面（R）
    1. わざの せつめいの 1 行目「いりょく60 あたり 100 PP 20/20」が 右で 切れる（「とくべつ」の とき）
       → 区切りの すきまを 7・6・6 から 5・4・4 ドットに（「あたり 」の 空白は tr/ja/jo_009.txt で けした）
    2. 2 行目「ふつう on ミュウツー (x1).」→「ミュウツーに ふつう x1」
       （名前・「に 」・こうかの じゅんに 描くよう プログラムを 入れかえ、かっこ（日本語の字に ない）を やめる）
    3. わざの 一覧の ゆうせんど「+1」の「+」（2E ＝ 日本語の字で「ん」）→ F9 04（日本語の字の ＋）
    4. のうりょくの「SpA」「SpD」→「とこう」「とぼう」（「こう」「ぼう」「すば」と そろえる。4 バイトの わく）
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000


def _bl_target(src, at):
    """at の Thumb の bl の飛び先（ROM オフセット）。bl でなければ None"""
    h1, h2 = struct.unpack_from('<HH', src, at)
    if h1 >> 11 != 0b11110 or h2 >> 11 != 0b11111:
        return None
    off = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
    if off & 0x400000:
        off -= 0x800000
    return at + 4 + off


def patch(r, enc, alloc_raw, tw):
    src = r.src
    n = 0
    skipped = []

    def same(off, b):
        return bytes(src[off:off + len(b)]) == b

    def put(off, new, old, room=None):
        """英語版が old のとき off に new を書く（room は書いてよい バイト数）"""
        nonlocal n
        if not same(off, old) or len(new) > (room if room is not None else len(old)):
            skipped.append('%07X' % off)
            return False
        r.put(off, new)
        n += 1
        return True

    def text(off, en, jp, room=None):
        e, j = enc(en) + b'\xff', enc(jp) + b'\xff'
        put(off, j, e, room)

    def repoint(slot, en_off, jp):
        """slot（英語版で en_off を指している）を、新しく置いた jp（FF なし）へ"""
        nonlocal n
        if struct.unpack_from('<I', src, slot)[0] != R + en_off:
            skipped.append('%07X ptr' % slot)
            return
        r.put(slot, struct.pack('<I', R + tw.alloc(jp)))
        n += 1

    # ================================================================ A. ポケトレ
    # （v1.0.4 では ポケトレの文は 0x5B9E20 からの 1 つのかたまりで、プログラムは頭 ＋ ずれ で指す）
    # --- 1. 「SELECT List」（0x5B9FD0、まど 7 に 右寄せ：0x812B7BE movs r2,#0x2B ＝ 43 − はば。英語版は はば 43 で x ＝ 0）
    #   まど 7 は 6 タイル（48 ドット）。SELECT の絵が 24 ドットなので、のこりは 24 ドット（日本語 3 字）。
    #   「いちらん」（32）は 入らない。まど 7 を 左へ 広げると、まだ みていない ポケモンの とき まど 7 を
    #   6 タイルの形で 描きもどす所が くずれる（見出しの わくが 8 ドット ずれる）ので、広げずに「リスト」にする
    text(0x5B9FD0, '{F8 05}List', '{F8 05}リスト')
    put(0x12B7BE, b'\x30\x22', b'\x2b\x22')          # 右はし 43 → 48（はば 24＋24 ＝ 48 で x ＝ 0）

    # --- 2. レーダーの左右の やじるし（まど 1・2 の x=6：0x812A6E0・0x812A6F8、0x5B9EA0 ＋ 0x30・0x38）。
    #   うしろの 00 は 4 バイトの わくの あき
    put(0x5B9ED0, b'\xf9\x02\xff', b'\x85\xff\x00')
    put(0x5B9ED8, b'\xf9\x03\xff', b'\x86\xff\x00')

    # --- 2b. 下の欄の 1 つ目「Land」（0x5B9E90）。0x812A22C で 頭（0x5B9E20）＋0x70 として じかに 指していて、
    #   表（0x5B9EAC）を かえても かわらない。その場で「りく」に（みず・き と そろえる）
    text(0x5B9E90, 'Land', 'りく')

    # --- 3. さがしている ときの 上の帯「Lv. 98」（0x5B9E28）→ F9 05（日本語の字の Lv）。うしろの 00 00 は あき
    put(0x5B9E28, enc('{F9 05}{FD 02}') + b'\xff\xff', enc('{LV}. {FD 02}') + b'\xff')
    #   右上の 向き（0x5B9E50 から 4 バイトずつ：7C・79・7A・7B ＝ 日本語の字に ない）→ F9 03・F9 00・F9 01・F9 02
    for off, en, jp in ((0x5B9E50, 0x7C, 0x03), (0x5B9E54, 0x79, 0x00), (0x5B9E58, 0x7A, 0x01), (0x5B9E5C, 0x7B, 0x02)):
        put(off, bytes([0xF9, jp, 0xFF]), bytes([en, 0xFF, 0x00]))
    #   「Move: {わざ}」（0x5B9E30）
    text(0x5B9E30, 'Move: {FD 02}', 'わざ:{FD 02}')
    #   まだ みていない ポケモンの「Search Lv. {数}」（0x5B9F0C）
    text(0x5B9F0C, 'Search {LV}. {FD 02}', 'サーチレベル {FD 02}')

    # --- 4. 下の帯（0x5BA09C を まど 6 に 0x74 − はば で）。もとの文 20 バイト＋FF の うしろ
    #   0x5BA0B1〜0x5BA0B3 は 4 バイトそろえの あき（0x5BA0B4 から 次の データ）なので 1 バイト はみ出してよい
    if same(0x5BA0B1, b'\x00\x00\x00'):
        text(0x5BA09C, '{F8 00}Find {F8 03}Mark {F8 01}Exit',
             '{F8 00}さがす{FC 11 04}{F8 03}しるし{FC 11 04}{F8 01}やめる', 22)
    else:
        skipped.append('5BA0B1 pad')

    # ================================================================ B. たたかいの じょうほうの画面
    # （v1.0.4 では 文を 描く関数（v1.0.1 の 0x809B00C）が なくなり、AddTextPrinterParameterized4（0x81B0400）と
    #   GetStringWidth（0x8275224）を その場で 呼んで x を 足していく）
    # --- 1. わざの せつめいの 1 行目（y=1：ぶんるい x=0x24、そのあと +7「いりょく」数、+6「あたり」数、+6「PP」数）
    put(0x84E88, b'\x29\x30', b'\x2b\x30')          # adds r0,#0x2B（0x24＋7）→ #0x29（0x24＋5）
    put(0x84F28, b'\x04\x33', b'\x06\x33')          # adds r3,#6 → #4
    put(0x84FB2, b'\x04\x33', b'\x06\x33')          # adds r3,#6 → #4

    # --- 2. 2 行目「こうか on なまえ (x1).」（0x80855E0〜0x80856D9：こうか（色 r7）・つなぎ（r5：" on " / " by "）・
    #   なまえ（0x2002D7E ＋ 0x8C × [sp+0x30]）・" (" を 色 9 で 描き、r5 ＝ 次の x にして 0x80856DA へ）
    #   → なまえ（色 9）→「に 」→ こうか（色 r7）→「 」の じゅんに 描く。かっこは 日本語の字に ないので やめる
    #   （このあと 0x80856DA からで 倍率（色 r7）と ")."（0x8582C の ポインタ → なし）を 描く）
    EFF = 0x855E0
    EFF_EN = bytes.fromhex('6346059303230699')     # mov r3,r12 ; str r3,[sp,#0x14] ; movs r3,#3 ; ldr r1,[sp,#0x18]
    ATP, GSW = 0x1B0400, 0x275224                   # AddTextPrinterParameterized4・GetStringWidth
    NAMES = 0x2002D7E
    ok = (same(EFF, EFF_EN) and bytes(r.d[EFF:EFF + 8]) == EFF_EN
          and same(0x85820, struct.pack('<I', NAMES)) and same(0x856DA, b'\x63\x46')
          and _bl_target(src, 0x8560C) == ATP and _bl_target(src, 0x85616) == GSW
          and same(0x85600, bytes.fromhex('0393029114332100')))
    if ok:
        from asm import assemble
        ni = R + tw.alloc(enc('に '))
        sp_ = R + tw.alloc(enc(' '))
        stub = r.add_code("""
            mov r3, r12
            str r3, [sp, #0x14]
            ldr r3, [sp, #0x30]
            movs r2, #0x8c
            muls r3, r2, r3
            ldr r2, =0x%X
            adds r3, r3, r2
            movs r5, #0x11
            movs r2, #9
            bl seg
            ldr r3, =0x%X
            movs r2, #9
            bl seg
            mov r3, r8
            movs r2, r7
            bl seg
            ldr r3, =0x%X
            movs r2, #9
            bl seg
            movs r6, #0
            movs r3, #3
            mov r10, r3
            ldr r3, =0x900
            mov r9, r3
            movs r3, #1
            rsbs r3, r3, #0
            mov r11, r3
            ldr r3, [sp, #0x14]
            mov r12, r3
            ldr r3, =0x%X
            bx r3
        @ seg：r3 の文を x=r5・y=0x13 に 色 {0, r2, 3} で描き、r5 に はばを 足す（sp は そのまま。r6・r10・r11 を使う）
        seg:
            mov r10, lr
            mov r11, r3
            ldr r1, [sp, #0x18]
            movs r0, #0
            strb r0, [r1]
            strb r2, [r1, #1]
            movs r0, #3
            strb r0, [r1, #2]
            str r1, [sp, #8]
            str r3, [sp, #0x10]
            movs r0, #0
            str r0, [sp]
            str r0, [sp, #4]
            subs r0, #1
            str r0, [sp, #0xc]
            movs r3, #0x13
            lsls r2, r5, #24
            lsrs r2, r2, #24
            movs r1, r4
            movs r0, #4
            ldr r6, =0x%X
            bl 9f
            movs r2, #0
            mov r1, r11
            movs r0, r4
            ldr r6, =0x%X
            bl 9f
            adds r5, r5, r0
            lsls r5, r5, #16
            lsrs r5, r5, #16
            bx r10
        9:
            bx r6
            .ltorg
        """ % (NAMES, ni, sp_, R + 0x856DA + 1, R + ATP + 1, R + GSW + 1))
        r.put(EFF, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (R + stub + 1), EFF), EFF_EN)
        n += 1
        repoint(0x8582C, 0x451BBE, b'')             # ")." → なし
        repoint(0x859D8, 0x448978, b'')             # "("（「…さきに うごく 」の うしろ。文に 空白が ある）→ なし
    else:
        skipped.append('%07X effect line' % EFF)

    # --- 3. わざの 一覧の ゆうせんど（0x80846E2：movs r2,#0xAE（-）、正なら subs r2,#0x80（+）を gStringVar1（[sp+0x28]、
    #   0x203B96C）の頭に、0x203B96D から 数。日本語の字の「+」は F9 04 で 2 バイトなので、数を 1 バイト うしろから書く
    PRI = 0x846E4
    PRI_EN = bytes.fromhex('002900dd803a0a9b')         # cmp r1,#0 ; ble ; subs r2,#0x80 ; ldr r3,[sp,#0x28]
    PRI2 = 0x846EE
    PRI2_EN = bytes.fromhex('ca1789185140090602230022090e8b48')
    if same(PRI, PRI_EN) and same(PRI2, PRI2_EN) and bytes(r.d[PRI:PRI + 8]) == PRI_EN \
            and same(0x8492C, struct.pack('<I', 0x0203B96D)):
        r.hook(PRI, PRI_EN, """
            ldr r3, [sp, #0x28]
            cmp r1, #0
            ble 1f
            movs r2, #0xF9
            strb r2, [r3]
            adds r3, #1
            movs r2, #4
        1:
            ldr r0, =RET
            bx r0
            .ltorg
        """)
        from asm import assemble
        code = assemble("""
            adds r0, r3, #1
            asrs r2, r1, #31
            adds r1, r1, r2
            eors r1, r2
            lsls r1, r1, #24
            lsrs r1, r1, #24
            movs r2, #0
            movs r3, #2
        """, PRI2)
        assert len(code) == len(PRI2_EN)
        r.put(PRI2, code, PRI2_EN)
        n += 2
    else:
        skipped.append('%07X priority' % PRI)

    #   わざの せつめいの「ゆうせんど +1 さきに うごく」（0x8085838〜：「Priority 」を 写し、正のとき
    #   0x8085858 で「+」（2E）を r3 に書いて r0 ＝ r3＋1 から 数）。日本語の字の「+」F9 04 は 2 バイトなので、
    #   0x8085858（movs r2,#0x2E ; strb r2,[r3] ; movs r3,#2 ; movs r2,#0）から とんで F9 04 を書き、
    #   数を 1 バイト うしろから書く（0x8085860 の bl ConvertIntToDecimalStringN へ もどる。r6 は この後 使われない）
    PD = 0x85858
    PD_EN = bytes.fromhex('2e221a7002230022')
    if same(PD, PD_EN) and same(0x85850, bytes.fromhex('0130002e')) and bytes(r.d[PD:PD + 8]) == PD_EN:
        from asm import assemble
        stub = r.add_code("""
            movs r2, #0xF9
            strb r2, [r3]
            movs r2, #4
            strb r2, [r3, #1]
            adds r0, #1
            movs r3, #2
            movs r2, #0
            ldr r6, =0x%X
            bx r6
            .ltorg
        """ % (R + PD + 8 + 1))
        r.put(PD, assemble('ldr r2, [pc, #0]\nbx r2\n.word 0x%X' % (R + stub + 1), PD), PD_EN)
        n += 1
    else:
        skipped.append('%07X priority text' % PD)

    # --- 4. のうりょくの 見出し（4 バイトの文）
    text(0x44A3B3, 'SpA', 'とこう')
    text(0x44A3AF, 'SpD', 'とぼう')

    if skipped:
        print('dexnav_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
