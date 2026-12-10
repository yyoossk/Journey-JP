"""バッグの SELECT（くわしい じょうほう）の まどの直し（Journey v1.0.4 の場所）。

  build.py から  bag_info_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（final_fixes の あと、ROM を書き出す前）。

  0. 「?????」の ポインタの もどし
     work/names_dict.json に「?????」→「さいだいHPの はんぶんを かいふく する」（わざマシンの説明）が まじっていて、
     「?????」だけの文を指す ポインタが この文へ 付けかえられることがある。v1.0.4 では「?????」だけの文
     （前が 00 か FF）は 0x464665・0x560EE0・0xFA7744 の 3 つ（v1.0.4 は同じ文を 1 つにまとめている）。
     0x560EE0 は きのみの表 gBerries の頭（0 番の きのみの名前）なので、GetBerryInfo（0x80EA32C）などが
     ちがう所を読み、きのみの かたさ・おおきさ・あじ などが でたらめになる。英語版と同じ ポインタに もどす
     （「?????」は 日本語の字でも ？？？？？）。
  1. きのみ（0x8244328。v1.0.1 の 0x827D550。v1.0.4 では AddTextPrinterParameterized4（0x81B0400）を
     まど・フォント・x・y を 引数で 呼ぶ形に かわった）
     a. 1 行目の あじ（まど 10、はば 144）：日本語の字は 1 字 10 ドットで、「からい しぶい あまい にがい すっぱい」
        （160）は 入らず、英語の x（5・35・56・87・120）では かさなって 右で 切れる
        → から・しぶ・あま・にが・すっぱ を x 2・30・58・86・114 に（x は movs r2,#x の 命令、
          文は 0x8244510〜0x8244520 の 定数。色は 英語版と同じ）
     b. 2 行目の おおきさ（0x8244454〜）：インチ（mm×1000/254）→ cm（mm×10）。小数点は 0xAD（日本語の字で「。」）
        → 0xB8（．）、うしろの「”」（0xB2）→「cm」（0x82444A8 から とんで書く）。x 3 → 2（0x82444C0）
     c. 2 行目の かたさ（0x8FA9078 からの表。0x8FA9018＋0x5C＋かたさ×4 で読む）→ とてもやわらかい・やわらかい・
        かたい・とてもかたい・かなりかたい（英語の Very soft・Soft・Hard・Very hard・Super hard。日本語版の きのみの かたさ）。
        x 0x20 → 46（0x82444EA）
     d. 2 行目の まど 9 は はば 88（11 タイル）で「3．5cm とてもやわらかい」（2＋31＋80）が 入らない
        → はば 16 タイル（128、右はしを 1 行目の まど 10 と そろえる）にして、タイルを 964〜995 に うつす
        （バッグの まどは 683 まで しか つかわない）。まどの表は 0xFA9818（8 バイトおき、v1.0.1 と同じ中身）
  2. わざマシン（0x82450D6〜。文は 0x8FA9098＋0x58（PP）・＋0x5C（Power）・＋0x64（Accuracy）・＋0x70（Appeal）・
     ＋0x78（Jam）で 指す。ポインタは ない。どれも GetStringRightAlignXOffset（0x8185E00）で まどの 右に よせる）
     a. 「Power」「Accuracy」→「いりょく」「めいちゅう」（その場所に書く）
        まど 4（はば 40）に 右寄せで、「めいちゅう」（49）は 入らない
        → まど 4 を 左へ 2 タイル 広げて はば 7 タイル（56、タイル 996〜1023）。左の あきは タイプの絵の 右がわ
     b. コンテストの「Appeal」（「アピール」は まど 7（はば 32）に 入らず「アピー」で 切れる）・「Jam」
        → 「Appeal」の場所（8 バイト）に「アピール{FC 11 04}」、「Jam」（4 バイトしかない）は
          0x824526A の adds r6,#0x78 を フックして 新しく置いた「ぼうがい{FC 11 04}」を指す。
          まど 7 を 左へ 1 タイル・右へ 1 タイル 広げて はば 6 タイル（48、タイル 940〜963）、
          文の うしろに 4 ドットの あき（右寄せで x 4）
  タイル 940〜1023 は バッグの どの まど（うごかして出る メニュー・メッセージの まど 524〜683、
  ROM の まどの表の いちばん うしろ 933）とも かさならない
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000

QMARK = b'\xac\xac\xac\xac\xac\xff'          # ?????
QMARK_AT = (0x464665, 0x560EE0, 0xFA7744)    # 「?????」だけの文（0x560EE0 は gBerries の頭）

WIN_T = 0xFA9818                             # バッグの まどの表（8 バイトおき）

FLAVORS = [
    # (文の 定数の場所, 英語の文の場所, x の命令（movs r2,#x）の場所, 英語の x, 日本語, 日本語の x)
    (0x244510, 0x4A8043, 0x244392, 0x05, 'から', 2),
    (0x244514, 0x44A5C7, 0x2443B8, 0x23, 'しぶ', 30),
    (0x244518, 0x4A7EBD, 0x2443DE, 0x38, 'あま', 58),
    (0x24451C, 0x4A7EFD, 0x244404, 0x57, 'にが', 86),
    (0x244520, 0x4A7E8E, 0x24442A, 0x78, 'すっぱ', 114),
]
FIRMNESS = [
    # (表の場所, 英語の文の場所, 日本語)
    (0xFA9078, 0x4A7FC6, 'とてもやわらかい'),
    (0xFA907C, 0x4A7FE8, 'やわらかい'),
    (0xFA9080, 0x4A7E55, 'かたい'),
    (0xFA9084, 0x4A7F90, 'とてもかたい'),
    (0xFA9088, 0x4A8038, 'かなりかたい'),
]
FIRM_BASE = 0x244508                         # ldr r2,=0x08FA9018（＋0x5C＋かたさ×4 で表を読む）
FIRM_X = 0x2444EA                            # movs r2,#0x20（かたさの x）
SIZE_X = 0x2444C0                            # movs r2,#3（おおきさの x）

TM_BASE_LIT = 0x245370                       # 0x08FA9098（わざマシンの見出しの頭。ldr r6 が 2 か所で読む）
TM_BASE = 0xFA9098
TM_JAM_HOOK = 0x245268                       # str r3,[sp,#8] ; adds r6,#0x78（Jam）; movs r3,#1 ; movs r1,#0xC


def _movs_r2(x):
    return bytes([x, 0x22])


def patch(r, enc, alloc_raw, tw):
    from asm import assemble
    src = r.src
    n = 0
    skipped = []

    def same(off, b):
        return bytes(src[off:off + len(b)]) == b

    def ptr_is(slot, off):
        return same(slot, struct.pack('<I', R + off))

    def put(off, new, old):
        nonlocal n
        if not same(off, old):
            skipped.append('%07X' % off)
            return False
        r.put(off, new)
        n += 1
        return True

    # ================================================================ 0. 「?????」の ポインタ
    for t in QMARK_AT:
        if not same(t, QMARK) or src[t - 1] not in (0x00, 0xFF):
            skipped.append('%07X ?????' % t)
            continue
        p = struct.pack('<I', R + t)
        k = src.find(p)
        while k >= 0:
            if k % 4 == 0 and bytes(r.d[k:k + 4]) != p:
                now = struct.unpack_from('<I', r.d, k)[0] - R
                if not (0 <= now < len(r.d)) or bytes(r.d[now:now + 6]) != QMARK:
                    r.put(k, p)
                    n += 1
            k = src.find(p, k + 1)

    # ================================================================ 1. きのみ
    # --- a. あじ
    if all(ptr_is(slot, en) and same(xs, _movs_r2(x)) and same(en, enc(['Spicy', 'Dry', 'Sweet', 'Bitter', 'Sour'][i]) + b'\xff')
           for i, (slot, en, xs, x, _, _) in enumerate(FLAVORS)):
        for slot, en, xs, x, jp, jx in FLAVORS:
            r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
            r.put(xs, _movs_r2(jx))
            n += 1
    else:
        skipped.append('244510 flavors')

    # --- b. おおきさ（0x8244454：r0 = mm×1000 → ÷254 を、r0 = mm×10 に）
    SZ = 0x244454
    SZ_EN = bytes.fromhex('5001801a80008018fe21c00064f094fb')
    SZ_JP = assemble('lsls r0, r2, #2\nadds r0, r0, r2\nlsls r0, r0, #1\n' + 'nop\n' * 5, SZ)
    DOT = 0x244488                                   # movs r3,#0xAD（小数点）
    END = 0x2444A8
    END_EN = bytes.fromhex('b22303704d334370')       # movs r3,#0xB2 ; strb r3,[r0] ; adds r3,#0x4D ; strb r3,[r0,#1]
    #   この あと subs r3,#1 ; subs r3,#0xFF（r3＝FF から −1 を作る）。r2 は 0x82444C0 まで 使わない
    if same(SZ, SZ_EN) and same(DOT, b'\xad\x23') and same(END, END_EN) and same(SIZE_X, _movs_r2(3)) \
            and bytes(r.d[END:END + 8]) == END_EN:
        assert len(SZ_JP) == len(SZ_EN)
        r.put(SZ, SZ_JP)
        r.put(DOT, b'\xb8\x23')                      # 小数点 0xAD（。）→ 0xB8（．）
        cm = enc('cm')
        r.hook(END, END_EN, """
            movs r3, #0x%02X
            strb r3, [r0]
            movs r3, #0x%02X
            strb r3, [r0, #1]
            movs r3, #0xFF
            strb r3, [r0, #2]
            ldr r2, =RET
            bx r2
            .ltorg
        """ % (cm[0], cm[1]))
        r.put(SIZE_X, _movs_r2(2))
        n += 4
    else:
        skipped.append('%07X size' % SZ)

    # --- c. かたさ
    if all(ptr_is(slot, en) for slot, en, _ in FIRMNESS) and same(FIRM_X, _movs_r2(0x20)) \
            and ptr_is(FIRM_BASE, FIRMNESS[0][0] - 0x5C - 4):
        for slot, en, jp in FIRMNESS:
            r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
            n += 1
        r.put(FIRM_X, _movs_r2(46))
    else:
        skipped.append('FA9078 firmness')

    # --- d. まど 9（左 13・上 18・はば 11・高さ 2・タイル 388）→ はば 16・タイル 964
    put(WIN_T + 9 * 8, bytes.fromhex('010d121002 01c403'.replace(' ', '')), bytes.fromhex('010d120b0201 8401'.replace(' ', '')))

    # ================================================================ 2. わざマシン
    if ptr_is(TM_BASE_LIT, TM_BASE):
        # --- a. いりょく・めいちゅう（もとの「Power」は 8 バイト、「Accuracy」は 12 バイトの わく）
        put(TM_BASE + 0x5C, enc('いりょく') + b'\xff', enc('Power') + b'\xff')
        put(TM_BASE + 0x64, enc('めいちゅう') + b'\xff', enc('Accuracy') + b'\xff')
        #   まど 4（左 19・上 16・はば 5・高さ 4・タイル 324）→ 左 17・はば 7・タイル 996
        put(WIN_T + 4 * 8, bytes.fromhex('01111007 0401e403'.replace(' ', '')), bytes.fromhex('01131005 04014401'.replace(' ', '')))

        # --- b. アピール・ぼうがい
        AP, JAM = TM_BASE + 0x70, TM_BASE + 0x78
        HOOK_EN = bytes.fromhex('0293783601230c21')  # str r3,[sp,#8] ; adds r6,#0x78 ; movs r3,#1 ; movs r1,#0xC
        if same(AP, enc('Appeal') + b'\xff\x00') and same(JAM, enc('Jam') + b'\xff') and same(TM_JAM_HOOK, HOOK_EN) \
                and bytes(r.d[TM_JAM_HOOK:TM_JAM_HOOK + 8]) == HOOK_EN \
                and same(TM_JAM_HOOK - 4, b'\x4b\x46\x3a\x40'):          # mov r3,r9 ; ands r2,r7
            #   うしろの {FC 11 04}（4 ドット すすめる）で はばを 44 に して、右寄せの x を 4 に（左の「15」・右の ハートの
            #   あいだの まんなか 140〜180 に くる）
            a = enc('アピール{FC 11 04}') + b'\xff'
            assert len(a) <= 8
            r.put(AP, a + b'\xff' * (8 - len(a)))
            jam = tw.alloc(enc('ぼうがい{FC 11 04}'))
            #   フックに入るとき r3 は こわれる（ldr r3 で とぶ）。もとの r3 は r9 と同じ（0x8245264 の mov r3,r9）。
            #   もどり先（0x8245270 movs r0,#7）で r0 を 書きなおすので、とび先に r0 を使う
            r.hook(TM_JAM_HOOK, HOOK_EN, """
                mov r3, r9
                str r3, [sp, #8]
                ldr r6, =0x%X
                movs r3, #1
                movs r1, #0xC
                ldr r0, =RET
                bx r0
                .ltorg
            """ % (R + jam))
            n += 2
            #   まど 7（左 18・上 16・はば 4・高さ 4・タイル 356）→ 左 17・はば 6・タイル 940
            put(WIN_T + 7 * 8, bytes.fromhex('01111006 0401ac03'.replace(' ', '')), bytes.fromhex('01121004 04016401'.replace(' ', '')))
        else:
            skipped.append('FA9108 appeal')
    else:
        skipped.append('245370 TM base')

    if skipped:
        print('bag_info_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
