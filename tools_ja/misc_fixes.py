"""たきびの クラフト・わざを おもいださせる画面・ずかんの のうりょく・ボックスの START の小さいまど の直し。

  build.py から  misc_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（summary_fixes3 の あと、ROM を書き出す前）。
  1. たきび → クラフト の画面に のこっていた英語（下の帯・ざいりょうの見出し・レシピの番号・一覧の「(1/2)」）
  2. わざを おもいださせる画面（能力の画面の わざのページで START）の見出し・いりょく・めいちゅう・アピール など
  3. ずかんの「のうりょく」の 種族値の数字が 右の わくに くっつく（右寄せの空白が 日本語の字の幅 8 になる）
  4. ボックスの START の小さいまど：「とくこう」「とくぼう」「とくせい」が 灰色の札の はしまで いっぱいで はみ出して見える
     （とくこう・とくぼう → とこ・とぼ）
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる（skipped）。
"""
import struct

R = 0x08000000


# ---------------------------------------------------------------- 1. クラフトの画面（Journey v1.0.4 の場所）
#   文は 0x857C4DC・0x857C4EC・0x857C520 などを もとにして 足した所で指している（文を指すポインタは ない）ので、
#   同じ場所に書く。v1.0.4 では どれも StringCopy・StringAppend で 1 字目から そのまま写す
#   （v1.0.1 のように 1 字目を プログラムに書きこんでは いない）。
#   下の帯の文（Ⓐ とじる・Ⓐ つくる・Ⓑ もどる）は 4 バイトそろえの 0x57C500・0x57C50C・0x57C518。
#   入る バイト数は、うしろの そろえの すき間（00）まで
CRAFT = [
    # (場所, 英語, 日本語, 入る バイト数（FF まで）)
    (0x57C500, '{F8 00} Close', '{F8 00} とじる', 12),
    (0x57C50C, '{F8 00} Craft', '{F8 00} つくる', 12),
    (0x57C518, '{F8 01} Back', '{F8 01} もどる', 8),
    (0x57C550, 'Recipe ', 'レシピ ', 8),           # 右上の見出し「レシピ 1/2 Ⓛ Ⓡ」（作り方が 2 つ以上あるとき）
    (0x57C530, 'Recipe book', 'レシピブック', 12),  # 「レシピブックを とじる」をえらんだときの右上の見出し
    (0x57C544, 'Ingredients', 'ざいりょう', 12),
    (0x57C558, ' ingredients', 'しゅるい ひつよう', 16),  # 「6しゅるい ひつよう」（ざいりょうが 4 つ以上のとき）
    (0x57C568, ' in Bag', ' もっている', 8),            # 「0/6 もっている」
    (0x57C570, '{F8 05} Show list', '{F8 05} いちらん', 16),
]


def patch_craft(r, enc, code, skipped):
    src, n = r.src, 0
    for off, en, jp, room in CRAFT:
        e, j = enc(en), enc(jp)
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or len(j) + 1 > room or len(e) + 1 > room \
                or any(src[off + len(e) + 1:off + room]):
            skipped.append('%07X %s' % (off, en))
            continue
        r.put(off, j + b'\xff' * (room - len(j)))
        n += 1
    # 一覧の右の「(1/2)」（同じ道具の作り方が 2 つ以上。0x81160A0〜）：「(」「)」は日本語の字では「シ」「ス」になる。
    # かっこを やめて「1/2」にする（「(」→ 空白、「)」→ 文の おわり）。
    #   1 つめ：「(」＝ r1（0x38＋0x24）を strb → 0x38＋0xC8＝0x100（下の バイトは 0）
    #           「)」＝ movs r3,#0x5D（r8 にも とっておき、2 つめで使う）; adds r3,#0xA2（＝FF、r9 にも）
    #   2 つめ：「(」＝ movs r2,#0x5C、「)」「FF」＝ r8・r9
    n += code(0x1160A6, b'\xc8\x31', b'\x24\x31')        # adds r1,#0x24 → #0xC8
    n += code(0x1160CC, b'\xff\x23', b'\x5d\x23')        # movs r3,#0x5D → #0xFF
    n += code(0x1160D4, b'\x00\x33', b'\xa2\x33')        # adds r3,#0xA2 → #0（r9 ＝ FF のまま）
    n += code(0x1160DA, b'\x00\x22', b'\x5c\x22')        # movs r2,#0x5C → #0
    return n


# ---------------------------------------------------------------- 2. わざを おもいださせる画面
#   v1.0.4 では 文を それぞれ プログラムの定数（0x81B1718〜0x81B1740・0x81B193C〜0x81B1948）で 直に 指している。
#   その場所に書く（ほかに 指している所は ない。「---」は ずかんの のうりょく（0x81E3204 など）とも 共通）。
#   「Teach which {FD 04} to {FD 02}?」の {FD 04} は 0x3EB0FF「Move」（0x81B89E4 で gStringVar3 に写す）。
#   その訳は tr/ja/fr_021.txt の 044DB17（v1.0.1 の場所）で「わざ」にする（バッグの「いどう」ではない）
RELEARN = [
    # いりょく・めいちゅう が ない わざの「---」（ずかんの のうりょく・能力の画面・この画面で使う）。
    # 「-」は日本語の字「ー」（8 ドット）になり 3 つで 24 ドット（英語は 18）。右寄せの所で左の見出しに
    # くっつき、右寄せでない所では わくで切れるので、2 つにする（ボックスの まどの どうぐ「ーー」と同じ）
    (0xFA7734, '---', 'ーー'),
    (0xFA2288, 'Battle moves', 'たたかう わざ'),
    (0xFA2264, 'Power/', 'いりょく/'),
    (0xFA2258, 'Accuracy/', 'めいちゅう/'),
    (0xFA2278, 'Contest moves', 'コンテスト わざ'),
    (0xFA2250, 'Appeal', 'アピール'),
    (0xFA224C, 'Jam', 'じゃま'),               # 3 バイトまで（後ろは「Appeal」）
    (0x3EB0EC, 'TM move', 'わざマシン'),         # レベルわざ・タマゴわざ・おしえわざ と同じ並び（tr に なかった）
]


def patch_relearn(r, enc, skipped):
    src, n = r.src, 0
    for off, en, jp in RELEARN:
        e, j = enc(en), enc(jp)
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or len(j) > len(e):
            skipped.append('%07X %s' % (off, en))
            continue
        r.put(off, j + b'\xff' * (len(e) + 1 - len(j)))
        n += 1
    return n


# ---------------------------------------------------------------- 3. ずかんの のうりょく の 種族値
#   0x81E3BAA などの 6 か所で ConvertIntToDecimalStringN(sp+0x38, 値, 右寄せ, 3) にしてから、
#   AddTextPrinterParameterized4（FONT_SMALL）で x=0x1F・0x51 に描く。右寄せの空白（0x00）は英語では 5 ドット、
#   日本語では日本語の字（8 ドット）なので「 45」が 3 ドット右へずれ、右の列の数字が わくに くっつく。
#   → 写したあと、頭の空白を「FC 11 05」（5 ドット すすめる）にかえる（summary_fixes3 の わざの PP と同じ）
DEX_STAT_HOOKS = [
    # (フックの場所, 英語版の 8 バイト, 「mov r3,r9」を フックの中で する か)
    (0x1E3BA8, '01 22 5b f0 4f ff 4b 46', True),     # movs r2,#1 ; bl ConvertInt ; mov r3,r9
    (0x1E3BF8, '03 23 01 22 5b f0 26 ff', False),    # movs r3,#3 ; movs r2,#1 ; bl ConvertInt
    (0x1E3C4C, '01 22 5b f0 fd fe 4b 46', True),
    (0x1E3C9C, '03 23 01 22 5b f0 d4 fe', False),
    (0x1E3CF0, '01 22 5b f0 ab fe 4b 46', True),
    (0x1E3D40, '03 23 01 22 5b f0 82 fe', False),
]
CONVERT_INT = 0x0823FA4D      # ConvertIntToDecimalStringN


def patch_dex_stats(r, skipped):
    n = 0
    for off, en, mov in DEX_STAT_HOOKS:
        en = bytes.fromhex(en)
        if bytes(r.src[off:off + 8]) != en or bytes(r.d[off:off + 8]) != en:
            skipped.append('%07X dex stat' % off)
            continue
        r.hook(off, en, '''
            push {r7}
            movs r2, #1
            movs r3, #3
            ldr r7, =0x%X
            bl 9f
            movs r0, r6                 @ r6 = sp+0x38（数字の文）
            movs r1, #0                 @ r1 = 頭の空白の数
        1:
            ldrb r2, [r0, r1]
            cmp r2, #0
            bne 2f
            adds r1, #1
            b 1b
        2:
            cmp r1, #0
            beq 8f
            movs r2, r1                 @ r2 = FF の場所
        3:
            ldrb r3, [r0, r2]
            cmp r3, #0xFF
            beq 4f
            adds r2, #1
            b 3b
        4:
            lsls r3, r1, #1             @ 空白 1 つにつき 2 バイト うしろへ
        5:
            ldrb r7, [r0, r2]
            adds r2, r2, r3
            strb r7, [r0, r2]
            subs r2, r2, r3
            cmp r2, r1
            beq 6f
            subs r2, #1
            b 5b
        6:
            movs r2, #0
        7:
            movs r7, #0xFC
            strb r7, [r0, r2]
            adds r2, #1
            movs r7, #0x11
            strb r7, [r0, r2]
            adds r2, #1
            movs r7, #5
            strb r7, [r0, r2]
            adds r2, #1
            subs r1, #1
            bne 7b
        8:
            pop {r7}
            %s
            ldr r2, =RET
            bx r2
        9:
            bx r7
            .ltorg
        ''' % (CONVERT_INT, 'mov r3, r9' if mov else ''))
        n += 1
    return n


# ---------------------------------------------------------------- 4. ボックスの START の小さいまど
#   見出しの灰色の札（地 5、字 A、かげ 7）は 24 ドット（とくせい・どうぐ は 28 ドット）で、
#   4 字の「とくこう」「とくぼう」「とくせい」は 札の はしから はしまで いっぱい（左は まどの わくの線に くっつく）。
#   字の絵（0xFAF57C）は 48 枚で あきが ないので、札を のばすことは できない（後ろの VRAM には別の絵）。
#   → とくこう・とくぼう は ずかんの「のうりょく」と同じ 2 字の「とこ」「とぼ」に（こう・ぼう・すば と そろう）。
#     とくせい は 字の間を つめて 札の 1〜26 ドットに。どうぐ も 1 ドット目から（と・ど の下半分の 8x8 を
#     とくせい と どうぐ で 分けあっているので、同じ所に描く）。px は まどの左の列から（summary_fixes.patch_box_popup と同じ）
POP_TILES, POP_MAP = 0xFAF57C, 0xFAF420
POP_REGIONS = [(0, 27, 13, 12), (17, 47, 13, 12)]
POP_CELLS = [
    # (消す x0, x1, y0, y1, 見出し, 描く x0, x1)
    (52, 75, 20, 34, 'とこ', 52, 75),
    (0, 23, 36, 50, 'とぼ', 0, 23),
    (0, 27, 56, 70, 'とくせい', 1, 26),
    (0, 27, 72, 86, 'どうぐ', 1, 21),
]


def patch_box_popup(r, enc, alloc_raw, tw, skipped):
    import summary_fixes

    def fn(px):
        for x0, x1, y0, y1, word, a, b in POP_CELLS:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if px[y][x] in (0xA, 7):
                        px[y][x] = 5
            summary_fixes._draw_prop(r.d, list(enc(word)), px, a, b, y0, 0xA, 7)
    return summary_fixes._bg_edit(r, alloc_raw, tw, POP_TILES, POP_MAP, POP_REGIONS, fn, skipped)


def patch(r, enc, alloc_raw, tw):
    n = 0
    skipped = []

    def code(off, new, old):
        """プログラムのバイト（英語版が old のときだけ）"""
        if bytes(r.src[off:off + len(old)]) != old:
            skipped.append('%07X code' % off)
            return 0
        r.put(off, new)
        return 1

    n += patch_craft(r, enc, code, skipped)
    n += patch_relearn(r, enc, skipped)
    n += patch_dex_stats(r, skipped)
    n += patch_box_popup(r, enc, alloc_raw, tw, skipped)
    if skipped:
        print('misc_fixes: 英語版とちがうので書かなかった所', skipped)
    return n
