"""バッグの SELECT（くわしい じょうほう）の まどの直し。

  build.py から  bag_info_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（final_fixes の あと、ROM を書き出す前）。

  0. 「?????」の ポインタの もどし
     work/names_dict.json に「?????」→「さいだいHPの はんぶんを かいふく する」（わざマシンの説明）が まじっていて、
     「?????」だけの文（0x4DFEC4・0xC679E0）を指す ポインタが それぞれ 13 か所 この文へ 付けかえられていた。
     0xC679E0 は きのみの表 gBerries の頭（0 番の きのみの名前）なので、GetBerryInfo（0x8101238）などが
     ちがう所を読み、きのみの かたさ・おおきさ・あじ（と 木の そだち方など）が でたらめになっていた
     （SELECT の 2 行目が「ああああ…」）。英語版と同じ ポインタに もどす（「?????」は 日本語の字でも ？？？？？）。
  1. きのみ（0x827D550）
     a. 1 行目の あじ（まど 10、はば 144）：日本語の字は 1 字 10 ドットで、「からい しぶい あまい にがい すっぱい」
        （160）は 入らず、英語の x（5・35・56・87・120）では かさなって 右で 切れていた
        → から・しぶ・あま・にが・すっぱ を x 2・30・58・86・114 に（色は 英語版と同じ）
     b. 2 行目の おおきさ：インチ（mm×1000/254）→ cm（mm×10）。小数点は 0xAD（日本語の字で「。」）→ 0xB8（．）、
        うしろの「”」（0xB2）→「cm」（0x827D61C から とんで書く）
     c. 2 行目の かたさ（0x9079FC0 の表）→ とてもやわらかい・やわらかい・かたい・とてもかたい・かなりかたい
        （英語の Very soft・Soft・Hard・Very hard・Super hard。日本語版の きのみの かたさ）
     d. 2 行目の まど 9 は はば 88（11 タイル）で「3．5cm とてもやわらかい」（2＋31＋80）が 入らない
        → はば 16 タイル（128、右はしを 1 行目の まど 10 と そろえる）にして、タイルを 964〜995 に うつす
        （バッグの まどは 683 まで しか つかわない）。おおきさは x 2、かたさは x 46
  2. わざマシン（0x827DF00〜）
     a. 「Power」「Accuracy」→「いりょく」「めいちゅう」（その場所に書く。ポインタはなく 0x9079FA8＋0x6C・0x74 で 指す）
        まど 4（はば 40）に 右寄せで、「めいちゅう」（49）は 入らない
        → まど 4 を 左へ 2 タイル 広げて はば 7 タイル（56、タイル 996〜1023）。左の あきは タイプの絵の 右がわ
     b. コンテストの「Appeal」（「アピール」と 訳されていたが まど 7（はば 32）に 入らず「アピー」で 切れる）・
        「Jam」（英語のまま）→ 0x827E278 の ポインタを 新しく置いた「アピール」（8 バイト）＋「ぼうがい」へ
        （「Jam」は「Appeal」の +8 で 指している）。まど 7 を 左へ 1 タイル・右へ 1 タイル 広げて はば 6 タイル
        （48、タイル 940〜963）、文の うしろに 4 ドットの あき（右寄せで x 4）
  タイル 940〜1023 は バッグの どの まど（うごかして出る メニュー・メッセージの まど 524〜683、
  ROM の まどの表の いちばん うしろ 933）とも かさならない
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000

QMARK = b'\xac\xac\xac\xac\xac\xff'          # ?????
QMARK_AT = (0x4DFEC4, 0xC679E0)

WIN_T = 0x1079C8C                            # バッグの まどの表（8 バイトおき）

FLAVORS = [
    # (文の ポインタ, 英語の文の場所, 位置の値の場所, 英語の x, 日本語, 日本語の x)
    (0x27D83C, 0x51053D, 0x27D840, 0x05, 'から', 2),
    (0x27D848, 0x5133A8, 0x27D84C, 0x23, 'しぶ', 30),
    (0x27D850, 0x5104F5, 0x27D854, 0x38, 'あま', 58),
    (0x27D858, 0x510502, 0x27D85C, 0x57, 'にが', 86),
    (0x27D860, 0x5104F0, 0x27D864, 0x78, 'すっぱ', 114),
]
FIRMNESS = [
    # (表の場所, 英語の文の場所, 日本語)
    (0x1079FC4, 0x510523, 'とてもやわらかい'),
    (0x1079FC8, 0x51052D, 'やわらかい'),
    (0x1079FCC, 0x5104EB, 'かたい'),
    (0x1079FD0, 0x510519, 'とてもかたい'),
    (0x1079FD4, 0x510532, 'かなりかたい'),
]


def _pos(x, y=1, font=0x0C):
    """まどの文の 位置の値（フォント・x・y・いまの x）"""
    return bytes([font, x, y, x])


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
    if all(ptr_is(slot, en) and same(ps, _pos(x)) for slot, en, ps, x, _, _ in FLAVORS):
        for slot, en, ps, x, jp, jx in FLAVORS:
            r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
            r.put(ps, _pos(jx))
            n += 1
    else:
        skipped.append('27D83C flavors')

    # --- b. おおきさ（0x827D5C6：r0 = mm×1000 → ÷254 を、r0 = mm×10 に）
    SZ = 0x27D5C6
    SZ_EN = bytes.fromhex('5001801a80008018fe21c0008ef03ff8')
    SZ_JP = assemble('lsls r0, r2, #2\nadds r0, r0, r2\nlsls r0, r0, #1\n' + 'nop\n' * 5, SZ)
    END = 0x27D61C
    END_EN = bytes.fromhex('092203704d334370')       # movs r2,#9 ; strb r3,[r0] ; adds r3,#0x4D ; strb r3,[r0,#1]
    if same(SZ, SZ_EN) and same(0x27D5FA, b'\xad\x23') and same(END, END_EN) and same(0x27D61A, b'\xb2\x23') \
            and same(0x27D834, _pos(3)) and bytes(r.d[END:END + 8]) == END_EN:
        assert len(SZ_JP) == len(SZ_EN)
        r.put(SZ, SZ_JP)
        r.put(0x27D5FA, b'\xb8\x23')                  # 小数点 0xAD（。）→ 0xB8（．）
        cm = enc('cm')
        r.hook(END, END_EN, '''
            movs r3, #0x%02X
            strb r3, [r0]
            movs r3, #0x%02X
            strb r3, [r0, #1]
            movs r3, #0xFF
            strb r3, [r0, #2]
            movs r2, #9
            ldr r3, =RET
            bx r3
            .ltorg
        ''' % (cm[0], cm[1]))
        r.put(0x27D834, _pos(2))
        n += 4
    else:
        skipped.append('%07X size' % SZ)

    # --- c. かたさ
    if all(ptr_is(slot, en) for slot, en, _ in FIRMNESS) and same(0x27D86C, _pos(0x20)):
        for slot, en, jp in FIRMNESS:
            r.put(slot, struct.pack('<I', R + tw.alloc(enc(jp))))
            n += 1
        r.put(0x27D86C, _pos(46))
    else:
        skipped.append('1079FC4 firmness')

    # --- d. まど 9（左 13・上 18・はば 11・高さ 2・タイル 388）→ はば 16・タイル 964
    put(WIN_T + 9 * 8, bytes.fromhex('010d121002 01c403'.replace(' ', '')), bytes.fromhex('010d120b0201 8401'.replace(' ', '')))

    # ================================================================ 2. わざマシン
    # --- a. いりょく・めいちゅう（もとの「Power」は 8 バイト、「Accuracy」は 12 バイトの わく）
    put(0x107A014, enc('いりょく') + b'\xff', enc('Power') + b'\xff')
    put(0x107A01C, enc('めいちゅう') + b'\xff', enc('Accuracy') + b'\xff')
    #   まど 4（左 19・上 16・はば 5・高さ 4・タイル 324）→ 左 17・はば 7・タイル 996
    put(WIN_T + 4 * 8, bytes.fromhex('01111007 0401e403'.replace(' ', '')), bytes.fromhex('01131005 04014401'.replace(' ', '')))

    # --- b. アピール・ぼうがい（0x827E19C：r6 ＝「Appeal」、r6＋8 ＝「Jam」）
    if ptr_is(0x27E278, 0x107A028) and same(0x107A028, enc('Appeal') + b'\xff\x00') \
            and same(0x107A030, enc('Jam') + b'\xff'):
        #   うしろの {FC 11 04}（4 ドット すすめる）で はばを 44 に して、右寄せの x を 4 に（左の「15」・右の ハートの
        #   あいだの まんなか 140〜180 に くる）
        a = enc('アピール{FC 11 04}') + b'\xff'
        assert len(a) <= 8
        blk = a + b'\xff' * (8 - len(a)) + enc('ぼうがい{FC 11 04}') + b'\xff'
        r.put(0x27E278, struct.pack('<I', R + alloc_raw(tw, blk)))
        n += 1
        #   まど 7（左 18・上 16・はば 4・高さ 4・タイル 356）→ 左 17・はば 6・タイル 940
        put(WIN_T + 7 * 8, bytes.fromhex('01111006 0401ac03'.replace(' ', '')), bytes.fromhex('01121004 04016401'.replace(' ', '')))
    else:
        skipped.append('27E278 appeal')

    if skipped:
        print('bag_info_fixes: 英語版とちがうので書かなかった:', ', '.join(skipped))
    return n
