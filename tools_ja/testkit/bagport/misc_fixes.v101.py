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


# ---------------------------------------------------------------- 1. クラフトの画面
#   文は 0xCB1A9C（{F8 02}）を もとにして +7・+0x10・+0x1C・+0x28・+0x35・+0x40 を足して指している（ポインタはない）ので、
#   同じ場所に書く。下の帯の文（Ⓐ とじる・Ⓐ つくる・Ⓑ もどる）は 4 バイトそろえの 0xCB195C・0xCB1968・0xCB1974
#   （前の 0 は そろえの すきま）。
#   一部は最初の 1 字を プログラムに書きこんでいて（movs rX,#字 ; strb）、文は 2 字目から写している：
#     「Recipe 1/2」     0x81358CE  movs r3,#0xCC（R）  文は 0xCB1AA5 から
#     「6 ingredients」  0x8135F32  movs r3,#0x00（空白） 文は 0xCB1AC5 から
#     「0/6 in Bag」     0x8135F90  strb r4（空白）      文は 0xCB1AD5 から
CRAFT = [
    # (場所, 英語, 日本語, 入る バイト数（FF まで）)
    (0xCB195C, '{F8 00} Close', '{F8 00} とじる', 9),
    (0xCB1968, '{F8 00} Craft', '{F8 00} つくる', 9),
    (0xCB1974, '{F8 01} Back', '{F8 01} もどる', 8),
    (0xCB1AA4, 'Recipe ', 'レシピ ', 8),           # 右上の見出し「レシピ 1/2 Ⓛ Ⓡ」（作り方が 2 つ以上あるとき）
    (0xCB1AAC, 'Recipe book', 'レシピブック', 12),  # 「レシピブックを とじる」をえらんだときの右上の見出し
    (0xCB1AB8, 'Ingredients', 'ざいりょう', 12),
    (0xCB1AC4, ' ingredients', 'しゅるい ひつよう', 13),  # 「6しゅるい ひつよう」（ざいりょうが 4 つ以上のとき）
    (0xCB1AD1, '    in Bag', '    もっている', 11),      # 「0/6 もっている」
    (0xCB1ADC, '{F8 05} Show list', '{F8 05} いちらん', 18),
]


def patch_craft(r, enc, code, skipped):
    src, n = r.src, 0
    for off, en, jp, room in CRAFT:
        e, j = enc(en), enc(jp)
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or len(j) + 1 > room:
            skipped.append('%07X %s' % (off, en))
            continue
        r.put(off, j + b'\xff' * (room - len(j)))
        n += 1
    # 最初の 1 字を書きこんでいる所
    n += code(0x1358CE, bytes([enc('レ')[0]]), b'\xcc')        # 「Recipe」の R → レ
    n += code(0x135F32, bytes([enc('し')[0], 0x23]), b'\x00\x23')   # → 「し」（数字のすぐ後に「しゅるい」）
    # 一覧の右の「(1/2)」（同じ道具の作り方が 2 つ以上）：「(」「)」は日本語の字では「シ」「ス」になる。
    # かっこを やめて「1/2」にする（「(」→ 空白、「)」→ 文の おわり）。0x813535A の subs r3,#0x5B は
    # r3＝「)」から けたの数 2 を作っているので、いっしょに かえる
    n += code(0x135302, b'\x00\x22', b'\x5c\x22')        # movs r2,#0x5C → #0
    n += code(0x13533C, b'\xff\x23', b'\x5d\x23')        # movs r3,#0x5D → #0xFF
    n += code(0x13535A, b'\xfd\x3b', b'\x5b\x3b')        # subs r3,#0x5B → #0xFD（0xFF − 0xFD ＝ 2）
    n += code(0x135374, b'\xff\x23', b'\x5d\x23')        # movs r3,#0x5D → #0xFF
    return n


# ---------------------------------------------------------------- 2. わざを おもいださせる画面
#   0xF858EC を もとにして +4・+0x18・+0x20・+0x2C・+0x3C・+0x44 を足して指している（4 バイトそろえ。前の 0 は すきま）
#   「Teach which {FD 04} to {FD 02}?」の {FD 04} は 0x44DB17「Move」（0x81DA2F8 で gStringVar3 に写す。ほかに使う所はない）。
#   その訳は tr/ja/fr_021.txt の 044DB17 で「わざ」にする（バッグの「いどう」ではない）
RELEARN = [
    # いりょく・めいちゅう が ない わざの「---」（ずかんの のうりょく・能力の画面・この画面で使う）。
    # 「-」は日本語の字「ー」（8 ドット）になり 3 つで 24 ドット（英語は 18）。右寄せの所で左の見出しに
    # くっつき、右寄せでない所では わくで切れるので、2 つにする（ボックスの まどの どうぐ「ーー」と同じ）
    (0xF858EC, '---', 'ーー'),
    (0xF858F0, 'Battle moves', 'たたかう わざ'),
    (0xF85904, 'Power/', 'いりょく/'),
    (0xF8590C, 'Accuracy/', 'めいちゅう/'),
    (0xF85918, 'Contest moves', 'コンテスト わざ'),
    (0xF85928, 'Appeal', 'アピール'),
    (0xF85930, 'Jam', 'じゃま'),               # 3 バイトまで（後ろは色のデータ）
    (0x44DB04, 'TM move', 'わざマシン'),         # レベルわざ・タマゴわざ・おしえわざ と同じ並び（tr に なかった）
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
#   0x8306746 などの 6 か所で ConvertIntToDecimalStringN(sp+0x38, 値, 右寄せ, 3) にしてから、
#   AddTextPrinterParameterized4（FONT_SMALL）で x=0x1F・0x51 に描く。右寄せの空白（0x00）は英語では 5 ドット、
#   日本語では日本語の字（8 ドット）なので「 45」が 3 ドット右へずれ、右の列の数字が わくに くっつく。
#   → 写したあと、頭の空白を「FC 11 05」（5 ドット すすめる）にかえる（summary_fixes3 の わざの PP と同じ）
DEX_STAT_HOOKS = [
    # (フックの場所, 英語版の 8 バイト, 「mov r3,r9」を フックの中で する か)
    (0x306744, '01 22 67 f7 39 fc 4b 46', True),     # movs r2,#1 ; bl ConvertInt ; mov r3,r9
    (0x306794, '03 23 01 22 67 f7 10 fc', False),    # movs r3,#3 ; movs r2,#1 ; bl ConvertInt
    (0x3067E8, '01 22 67 f7 e7 fb 4b 46', True),
    (0x306838, '03 23 01 22 67 f7 be fb', False),
    (0x30688C, '01 22 67 f7 95 fb 4b 46', True),
    (0x3068DC, '03 23 01 22 67 f7 6c fb', False),
]
CONVERT_INT = 0x0826DFBD      # ConvertIntToDecimalStringN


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
#   字の絵（0x107ED0C）は 48 枚で あきが ないので、札を のばすことは できない（後ろの VRAM には別の絵）。
#   → とくこう・とくぼう は ずかんの「のうりょく」と同じ 2 字の「とこ」「とぼ」に（こう・ぼう・すば と そろう）。
#     とくせい は 字の間を つめて 札の 1〜26 ドットに。どうぐ も 1 ドット目から（と・ど の下半分の 8x8 を
#     とくせい と どうぐ で 分けあっているので、同じ所に描く）。px は まどの左の列から（summary_fixes.patch_box_popup と同じ）
POP_TILES, POP_MAP = 0x107ED0C, 0x107EBB0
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
