"""ずかん・トロフィー・わざの M-INFO・ポケモンセンターの地図などの表示の直し（日本語の字の幅に合わせる）。

  build.py から  dex_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（ほかの直しのあと、ROM を書き出す前）。

日本語の字は 8 ドット（かな・空白 0x00）。数字・英字・「/」「:」は RenderText のフック（0x2B010C）で
英語の字（せまい）で描かれる。Journey の画面は英語の字の幅で作られているので、空白や字の数で
はみ出す所を、短い言い方・位置のバイト・プログラムの小さな直しで合わせる。
英語版と同じ中身か（r.src）を確かめてから書く。ちがうときは書かずに知らせる。
"""
import struct

R = 0x08000000


def _str_at(src, off):
    return bytes(src[off:src.index(b'\xff', off)])


def patch(r, enc, alloc_raw, tw):
    src = r.src
    n = 0
    skipped = []

    def inplace(off, en, jp, room=None):
        """off の英語の文（FF まで）を、同じ場所に日本語で書く（room はうしろの FF をふくめたバイト数）"""
        nonlocal n
        e, j = enc(en), enc(jp)
        size = room if room is not None else len(e) + 1
        if bytes(src[off:off + len(e) + 1]) != e + b'\xff' or len(j) + 1 > size:
            skipped.append('%07X %s' % (off, en))
            return
        r.put(off, j + b'\xff')
        n += 1

    def code(off, new, old):
        """プログラムのバイト（英語版が old のときだけ）"""
        nonlocal n
        if bytes(src[off:off + len(old)]) != old:
            skipped.append('%07X code' % off)
            return
        r.put(off, new)
        n += 1

    def repoint(slot, en_ptr, jp_bytes):
        """slot（英語版で en_ptr を指している）を、新しく置いた jp_bytes（FF なし）へ"""
        nonlocal n
        if struct.unpack_from('<I', src, slot)[0] != en_ptr:
            skipped.append('%07X ptr' % slot)
            return
        r.put(slot, struct.pack('<I', R + tw.alloc(jp_bytes)))
        n += 1

    # --- 1. ずかんの「のうりょく」：わざの「1 / 116」（{FD 02} / {FD 03}）。日本語の空白は 8 ドットで、
    #        右のタイプの絵（ノーマル）に重なるので、空白をなくす（ずかんの 5 か所から指されている）
    inplace(0x11F94B0, '{FD 02} / {FD 03}', '{FD 02}/{FD 03}')
    #        下の帯「Ⓐきりかえ   ✚わざ」：空白 3 つ（24 ドット）で「わざ」が右の端で切れるので 1 つに
    inplace(0x11F96D8, '{F8 00}Toggle   {F8 0A}Moves', '{F8 00}きりかえ {F8 0A}わざ')

    #        「せつめい」の「Ht」「Wt」（英字なので英語の字で出ていた）。ポインタはなく、4 バイトずつの枠
    #        （「Ht」FF 00・「Wt」FF 00）。すぐ後の 0xFED244 は build.py の「??? m」
    inplace(0xFED23C, 'Ht', 'たかさ', 4)
    inplace(0xFED240, 'Wt', 'おもさ', 4)

    # --- 2. ずかんの「しんか」：「フシギソウ: Lv↑16.」
    #   進化の方法の x ＝ 21 ＋ 8×(深さ＋1) ＋ 名前の字の数 × 字の最大の幅（FONT_SMALL の英語の字 5）。
    #   日本語の名前は 1 字 8 ドットなので、名前と「Lv」が重なっていた → 字の数 × 8 にする
    #   （0x304A0C: muls r6, r0, r6 → lsls r6, r6, #3）
    code(0x304A0C, b'\xf6\x00', b'\x46\x43')
    #   「{LV}{UP_ARROW}」は日本語の字で「ゃル」になる（build.py で F9 05 だけにしていて ↑ がなかった）。
    #   日本語フォントの Lv（F9 05）と ↑（F9 00、英語版の「{F9 00}coolness」と同じ記号）にする
    repoint(0x304BF4, R + 0x513129, enc('{F9 05}{F9 00}'))
    #   さいごの「.」は日本語では「。」になる（「Lv↑16。」）。日本語では付けない（空の文を指す）
    repoint(0x304F94, R + 0x51188F, b'')
    #   下の帯「✚しんか  Ⓐけってい  STARTすがた」：「すがた」が帯の右からはみ出す。空白を 1 つずつにし、「けってい」（Check：えらんだポケモンの ずかんを みる）を「みる」に
    inplace(0x11F8B30, '{F8 0A}Evos  {F8 00}Check  {F8 04}Forms', '{F8 0A}しんか {F8 00}みる {F8 04}すがた')

    # --- 3. トロフィーの一覧：名前の欄は 70 ドット（かな 8 字）まで。9 字以上の名前を短く。
    #   表 0xB30984（20 バイトおき、+0 が名前）の名前のポインタだけを付けかえる
    #   （同じ英語の文がほかの所でも使われているもの（Cooltrainer など）があるので tr は変えない）
    TROPHY = 0xB30984
    for k, en, jp in (
            (1, 'Kanto Hiker', 'カントーハイカー'),
            (7, 'Poké Radar Pro', 'ポケトレマスター'),
            (8, 'Rookie Trainer', 'ルーキー'),
            (9, 'Ace Trainer', 'バトルエース'),
            (10, 'Battle Legend', 'バトルでんせつ'),
            (12, 'Cooltrainer', 'エリート'),
            (21, 'Oh? An Egg!', 'おや？タマゴだ！'),
            (23, 'Oh? Evolving!', 'おや？しんかだ！'),
            (28, 'Silph Mogul', 'シルフのおおもの'),
            (31, 'First Gym Win', 'ジムはつしょうり'),
            (32, 'Kanto Rising', 'カントーのホープ'),
            (35, 'Elite Ready', 'めざせしてんのう'),
            (37, 'Nurse Joy Fan', 'ジョーイファン'),
            (38, 'Kanto Camper', 'キャンプマスター'),
            (42, 'Kanto Explorer', 'カントーたんけん'),
            (43, 'Seafloor Find', 'うみの おたから'),
            (44, 'Itemfinder Ace', 'ダウジングエース'),
            (46, 'Kanto Legend', 'カントーでんせつ')):
        slot = TROPHY + 20 * k
        p = struct.unpack_from('<I', src, slot)[0]
        if not (R <= p < R + len(src)) or _str_at(src, p - R) != enc(en):
            skipped.append('trophy %d %s' % (k, en))
            continue
        repoint(slot, p, enc(jp))

    # --- 4. たたかいの M-INFO（わざの説明の窓）の「CAT: 」「PWR: 」「ACC: 」
    #   プログラム（0x71E52〜）が 0x8C2C6D0 ＋ 0x2C / 0x34 / 0x3C から 7 バイトずつスタックへ写し、
    #   1 字目は命令の中（movs r1,#字）で書き、2 字目からを写した所からつなげる。
    #   位置は {FC 13 xx}（0x72118・0x7211C・0x72120 の 4 バイトの 3 バイト目）で 3・56・108。
    #   日本語の「ぶんるい」は分類の絵（スプライト x=38）の前に入らないので、字はなしにして絵を左へ。
    #   「いりょく 」を 20、「めいちゅう 」を 80 から（窓の中は 147 ドットまで）
    if bytes(src[0xC2C6FC:0xC2C714]) == enc('CAT: ') + b'\xff\x00\x00' + enc('PWR: ') + b'\xff\x00\x00' + enc('ACC: ') + b'\xff\x00\x00':
        r.put(0xC2C6FD, b'\xff')                         # 「CAT: 」→ 空白 1 つ（1 字目は命令の中）
        code(0x71F0E, b'\x00\x21', b'\xbd\x21')          # movs r1,#'C' → movs r1,#0（空白）
        j = enc('いりょく ')
        r.put(0xC2C705, j[1:] + b'\xff')                 # 「PWR: 」
        code(0x71F58, bytes([j[0], 0x21]), b'\xca\x21')  # movs r1,#'P' → 'い'
        j = enc('めいちゅう ')
        assert len(j) <= 6
        r.put(0xC2C70D, j[1:] + b'\xff')                 # 「ACC: 」
        code(0x71FCC, bytes([j[0], 0x21]), b'\xbb\x21')  # movs r1,#'A' → 'め'
        code(0x7211E, b'\x14', b'\x38')                  # いりょく の位置 56 → 20
        code(0x72122, b'\x50', b'\x6c')                  # めいちゅう の位置 108 → 80
        code(0x721DE, b'\x12\x22', b'\x26\x22')          # 分類の絵 x 38 → 18（CreateSpriteAt の movs r2,#38）
    else:
        skipped.append('M-INFO labels')

    # --- 5. ポケモンセンターの壁の地図「{FD 01} took a closer look at the\n{FD 0E} region map.」
    #   （スクリプトの loadword 0 から読まれ、訳がなかった）
    inplace(0x36CC0C, '{FD 01} took a closer look at the\\n{FD 0E} region map.',
            '{FD 01}は {FD 0E}の ちずを\\nじっくり みた')

    if skipped:
        print('dex_fixes とばした:', ', '.join(skipped))
    return n
