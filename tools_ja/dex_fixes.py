"""ずかん・トロフィー・わざの M-INFO・ポケモンセンターの地図などの表示の直し（日本語の字の幅に合わせる）。

  build.py から  dex_fixes.patch(r, enc, alloc_raw, tw)  で呼ぶ（ほかの直しのあと、ROM を書き出す前）。

日本語の字は 8 ドット（かな・空白 0x00）。数字・英字・「/」「:」は RenderText のフック（0x27448C）で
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
    inplace(0x9C0908, '{FD 02} / {FD 03}', '{FD 02}/{FD 03}')
    #        下の帯「Ⓐきりかえ   ✚わざ」：空白 3 つ（24 ドット）で「わざ」が右の端で切れるので 1 つに
    inplace(0x9C0B30, '{F8 00}Toggle   {F8 0A}Moves', '{F8 00}きりかえ {F8 0A}わざ')

    #        「せつめい」の「Ht」「Wt」（英字なので英語の字で出ていた）。ポインタはなく、4 バイトずつの枠
    #        （「Ht」FF 00・「Wt」FF 00）。すぐ後の 0x9BC870 は build.py の「??? m」
    inplace(0x9BC868, 'Ht', 'たかさ', 4)
    inplace(0x9BC86C, 'Wt', 'おもさ', 4)

    # --- 2. ずかんの「しんか」：「フシギソウ: Lv↑16.」
    #   進化の方法の x ＝ 21 ＋ 8×(深さ＋1) ＋ 名前の字の数 × 字の最大の幅（FONT_SMALL の英語の字 5）。
    #   日本語の名前は 1 字 8 ドットなので、名前と「Lv」が重なっていた → 字の数 × 8 にする
    #   （0x1E1AE2: muls r6, r0, r6 → lsls r6, r6, #3）
    code(0x1E1AE2, b'\xf6\x00', b'\x46\x43')
    #   「{LV}{UP_ARROW}」は日本語の字で「ゃル」になる（build.py で F9 05 だけにしていて ↑ がなかった）。
    #   日本語フォントの Lv（F9 05）と ↑（F9 00、英語版の「{F9 00}coolness」と同じ記号）にする
    repoint(0x1E1CC8, R + 0x478DDD, enc('{F9 05}{F9 00}'))
    #   さいごの「.」は日本語では「。」になる（「Lv↑16。」）。日本語では付けない（空の文を指す）
    repoint(0x1E2068, R + 0x478D7F, b'')
    #   下の帯「✚しんか  Ⓐけってい  STARTすがた」：「すがた」が帯の右からはみ出す。空白を 1 つずつにし、「けってい」（Check：えらんだポケモンの ずかんを みる）を「みる」に
    inplace(0x9BFF88, '{F8 0A}Evos  {F8 00}Check  {F8 04}Forms', '{F8 0A}しんか {F8 00}みる {F8 04}すがた')

    # --- 3. トロフィーの一覧：名前の欄は 70 ドット（かな 8 字）まで。9 字以上の名前を短く。
    #   表 0x4B26E0（20 バイトおき、+0 が名前）の名前のポインタだけを付けかえる
    #   （同じ英語の文がほかの所でも使われているもの（Cooltrainer など）があるので tr は変えない）
    TROPHY = 0x4B26E0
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
    #   プログラム（0x60DAA〜）が 0x852816C ＋ 0・8・0x10 から 7 バイトずつスタックへ写し（FF まで そのまま使う）、
    #   {FC 13 xx}（0x60F7C・0x60F80・0x60F84 の 4 バイトの 3 バイト目、x ＝ 3・56・108）のあとにつなげる。
    #   日本語の「ぶんるい」は分類の絵（スプライト x=38）の前に入らないので、字は空白だけにして絵を左へ。
    #   「いりょく 」を 20、「めいちゅう 」を 80 から（窓の中は 147 ドットまで）。文は 7 バイト（FF こみ）まで
    LBL = 0x52816C
    if bytes(src[LBL:LBL + 24]) == enc('CAT: ') + b'\xff\x00\x00' + enc('PWR: ') + b'\xff\x00\x00' + enc('ACC: ') + b'\xff\x00\x00' \
            and struct.unpack_from('<I', src, 0x60F78)[0] == R + LBL:
        for off, jp in ((LBL, ' '), (LBL + 8, 'いりょく '), (LBL + 16, 'めいちゅう ')):
            j = enc(jp) + b'\xff'
            assert len(j) <= 7
            r.put(off, j + b'\x00' * (7 - len(j)))
            n += 1
        code(0x60F82, b'\x14', b'\x38')                  # いりょく の位置 56 → 20（FC 13 38 FF）
        code(0x60F86, b'\x50', b'\x6c')                  # めいちゅう の位置 108 → 80（FC 13 6C FF）
        code(0x60F58, b'\x12\x21', b'\x26\x21')          # 分類の絵 x 38 → 18（CreateSprite の movs r1,#38）
    else:
        skipped.append('M-INFO labels')

    # --- 5. ポケモンセンターの壁の地図「{FD 01} took a closer look at the\n{FD 0E} region map.」
    #   （スクリプトの loadword 0 から読まれ、訳がなかった）
    inplace(0x30A114, '{FD 01} took a closer look at the\\n{FD 0E} region map.',
            '{FD 01}は {FD 0E}の ちずを\\nじっくり みた')

    if skipped:
        print('dex_fixes とばした:', ', '.join(skipped))
    return n
