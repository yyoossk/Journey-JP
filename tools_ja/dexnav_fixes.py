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


def _bl(at, to):
    """Thumb の bl（at から to へ、どちらも ROM オフセット）を .short 2 つで"""
    d = (to - (at + 4)) >> 1
    return '.short 0x%04X, 0x%04X' % (0xF000 | ((d >> 11) & 0x7FF), 0xF800 | (d & 0x7FF))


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
    # --- 1. 「SELECT List」（0xD159E0、まど 7 に 右寄せ：0x8151F90 movs r2,#0x2B ＝ 43 − はば。英語版は はば 43 で x ＝ 0）
    #   まど 7 は 6 タイル（48 ドット、0xD15DF0 の表）。SELECT の絵が 24 ドットなので、のこりは 24 ドット（日本語 3 字）。
    #   「いちらん」（32）は 入らない。まど 7 を 左へ 広げると、まだ みていない ポケモンの とき まど 7 を
    #   6 タイルの形で 描きもどす所が くずれる（見出しの わくが 8 ドット ずれる）ので、広げずに「リスト」にする
    text(0xD159E0, '{F8 05}List', '{F8 05}リスト')
    put(0x151F90, b'\x30\x22', b'\x2b\x22')          # 右はし 43 → 48（はば 24＋24 ＝ 48 で x ＝ 0）

    # --- 2. レーダーの左右の やじるし（まど 1・2 の x=6：0x8152947・0x815295F）。うしろの 00 00 は 4 バイトそろえの あき
    put(0xD15A3C, b'\xf9\x02\xff', b'\x85\xff\x00')
    put(0xD15A40, b'\xf9\x03\xff', b'\x86\xff\x00')

    # --- 3. さがしている ときの 上の帯（0x814C6E2〜：もと 0xCEF554 ＋ 0x74 を x=0x5C に）
    put(0xCEF5C8, enc('{F9 05}{FD 02}') + b'\xff\xff', enc('{LV}. {FD 02}') + b'\xff')
    #   右上の 向き（0x8149608：0xCEF0D4 ＋ 0・4・8・0xC、FONT_NORMAL で x=0xD4）。1 つ 4 バイト
    for off, en, jp in ((0xCEF0D4, 0x7B, 0x02), (0xCEF0D8, 0x7C, 0x03), (0xCEF0DC, 0x79, 0x00), (0xCEF0E0, 0x7A, 0x01)):
        put(off, bytes([0xF9, jp, 0xFF]), bytes([en, 0xFF, 0x00]))
    #   「Move: {わざ}」（0x814C7FA：0xCEF554 ＋ 0x7C を x=0x7A に）
    text(0xCEF5D0, 'Move: {FD 02}', 'わざ:{FD 02}')
    #   まだ みていない ポケモンの「Search Lv. {数}」（0x814D408：0xCEF5D4 ＋ 0x5C を x=0x20・y=0x0C に）
    text(0xCEF630, 'Search {LV}. {FD 02}', 'サーチレベル {FD 02}')

    # --- 4. 下の帯（0x8155B8C：0xD15DF0 ＋ 0x3C を まど 6 に 0x74 − はば で）。もとの文 20 バイト＋FF の うしろ
    #   0xD15E41〜0xD15E43 は 4 バイトそろえの あき（0xD15E44 から 色の表）なので 1 バイト はみ出してよい
    if same(0xD15E41, b'\x00\x00\x00'):
        text(0xD15E2C, '{F8 00}Find {F8 03}Mark {F8 01}Exit',
             '{F8 00}さがす{FC 11 04}{F8 03}しるし{FC 11 04}{F8 01}やめる', 22)
    else:
        skipped.append('D15E41 pad')

    # ================================================================ B. たたかいの じょうほうの画面
    # --- 1. わざの せつめいの 1 行目（0x809B3C4〜：ぶんるい x=0x24、そのあと +7「いりょく」数、+6「あたり」数、+6「PP」数）
    put(0x9B3D8, b'\x05\x30', b'\x07\x30')          # adds r0,#7 → #5
    put(0x9B418, b'\x04\x31', b'\x06\x31')          # adds r1,#6 → #4
    put(0x9B44A, b'\x04\x31', b'\x06\x31')          # adds r1,#6 → #4

    # --- 2. 2 行目「こうか on なまえ (x1).」（0x809BA5A〜0x809BA8D：seg(font r4, x, y 0x13, 文, 色 [sp]) を 3 回）
    #   英語版：こうか（色 r6）→ r8（" on " / " by "）→ なまえ（0x200087A ＋ 0x8C × [sp+0x20]）
    #   → なまえ（色 9）→「に 」（0x809BC64 の " on " を つけかえ）→ こうか（色 r6）。r8 に こうかの文を とっておく
    #   （r8 は このあと 使われない。r7 は このあとの「 (」で 色 9 として 使われる）
    EFF = 0x9BA5A
    EFF_EN = bytes.fromhex('1322112120000096fff7d3fa092701004346132220000097fff7cbfa8c23089a5a4313006e4a01009b1820001322'
                           '0097fff7bffa')
    if same(EFF, EFF_EN) and same(0x9BC38, struct.pack('<I', 0x0200087A)) and same(0x9BC64, struct.pack('<I', R + 0x4F68F2)):
        from asm import assemble
        code = assemble('''
            mov r8, r3
            ldr r3, [sp, #0x20]
            movs r2, #0x8c
            muls r3, r2, r3
            ldr r2, [pc, #0x1d4]        @ 0x809BC38 = 0x0200087A
            adds r3, r3, r2
            movs r7, #9
            str r7, [sp]
            movs r2, #0x13
            movs r1, #0x11
            movs r0, r4
            %s
            movs r1, r0
            ldr r3, [pc, #0x1ec]        @ 0x809BC64（に ）
            movs r2, #0x13
            movs r0, r4
            %s
            movs r1, r0
            mov r3, r8
            str r6, [sp]
            movs r2, #0x13
            movs r0, r4
            %s
        ''' % (_bl(0x9BA70, 0x9B00C), _bl(0x9BA7C, 0x9B00C), _bl(0x9BA8A, 0x9B00C)), EFF)
        assert len(code) == len(EFF_EN), len(code)
        r.put(EFF, code)
        n += 1
        repoint(0x9BC64, 0x4F68F2, enc('に '))
        #   かっこ（0x5C・0x5D は 日本語の字で「シ」「ス」、日本語の字に かっこは ない）と 最後の「.」を やめる
        repoint(0x9BC3C, 0x4F5F42, enc(' '))        # " (" → 空白
        repoint(0x9BC44, 0x4F5AF7, b'')             # ")." → なし
        repoint(0x9BC5C, 0x4F4C98, b'')             # "("（「…さきに うごく 」の うしろ。文に 空白が ある）→ なし
    else:
        skipped.append('%07X effect line' % EFF)

    # --- 3. わざの 一覧の ゆうせんど（0x809770A：movs r2,#0xAE（-）、正なら subs r2,#0x80（+）を gStringVar1 の頭に、
    #   0x2003EB9 から 数。日本語の字の「+」は F9 04 で 2 バイトなので、数を 1 バイト うしろから書く
    PRI = 0x9770C
    PRI_EN = bytes.fromhex('002900dd803a099b')         # cmp r1,#0 ; ble ; subs r2,#0x80 ; ldr r3,[sp,#0x24]
    PRI2 = 0x97716
    PRI2_EN = bytes.fromhex('ca1789185140090600220223090e7c48')
    if same(PRI, PRI_EN) and same(PRI2, PRI2_EN) and bytes(r.d[PRI:PRI + 8]) == PRI_EN:
        r.hook(PRI, PRI_EN, '''
            ldr r3, [sp, #0x24]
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
        ''')
        from asm import assemble
        code = assemble('''
            adds r0, r3, #1
            asrs r2, r1, #31
            adds r1, r1, r2
            eors r1, r2
            lsls r1, r1, #24
            lsrs r1, r1, #24
            movs r2, #0
            movs r3, #2
        ''', PRI2)
        assert len(code) == len(PRI2_EN)
        r.put(PRI2, code)
        n += 2
    else:
        skipped.append('%07X priority' % PRI)

    #   わざの せつめいの「ゆうせんど +1 さきに うごく」（0x809BAEC〜：「Priority 」を gStringVar1 に うつし、
    #   0x809BB16 で「+」（2E）を書いて その次から 数）。日本語の字の「+」F9 04 は 2 バイトなので、
    #   0x809BB10（adds r0,#2 ; cmp r2,#0 ; ble 0x809BBCE ; movs r2,#0x2E）から とんで、正のときは
    #   F9 04 を書き 数を 1 バイト うしろから（0x809BB1A へ もどる）、負のときは もとの 0x809BBCE（「-」）へ
    PD = 0x9BB10
    PD_EN = bytes.fromhex('0230002a5bdd2e22')
    if same(PD, PD_EN) and same(PD + 8, bytes.fromhex('1a7000220223')) and bytes(r.d[PD:PD + 8]) == PD_EN:
        #   r.hook は r3 を つかうが、ここの r3 は「+」を書く場所なので、r2（r11 の 写し）で とぶ
        from asm import assemble
        stub = r.add_code('''
            adds r0, #2
            mov r2, r11
            cmp r2, #0
            bgt 1f
            ldr r2, =0x0809BBCF
            bx r2
        1:
            movs r2, #0xF9
            strb r2, [r3]
            movs r2, #4
            strb r2, [r3, #1]
            adds r0, #1
            ldr r3, =0x0809BB1B
            bx r3
            .ltorg
        ''')
        r.put(PD, assemble('ldr r2, [pc, #0]\nbx r2\n.word 0x%X' % (R + stub + 1), PD))
        n += 1
    else:
        skipped.append('%07X priority text' % PD)

    # --- 4. のうりょくの 見出し（0xC4B18C からの表が 4 バイトの文を 指す）
    text(0x5131A0, 'SpA', 'とこう')
    text(0x51319C, 'SpD', 'とぼう')

    if skipped:
        print('dexnav_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
