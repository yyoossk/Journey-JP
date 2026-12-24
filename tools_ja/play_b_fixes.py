"""テストプレイ（work/play104_b.md の B1〜B6）で見つけた 日本語版だけの直し。場所は Journey v1.0.4。

  build.py から  play_b_fixes.patch(r, enc)  で呼ぶ（bag_info_fixes の あと、reclaim の前）。
  書く所は どれも 英語版（r.src）の中身を確かめてから書く。いまの中身（r.d）が もう英語でなければ 書かずに知らせる。

  1. ゲーム内こうかんの 相手の名前（おや）と ポケモンの ニックネーム（B1）
     こうかんの表（0x11C0870、1 件 0x3C バイト、13 件。ニックネーム +0x00 の 13 バイト、おや +0x2B の 11 バイト、
     おやの せいべつ +0x36）。ファイアレッドの こうかん（ミミエン など）は Journey には ない（どれも 新しい こうかん）ので、
     日本語の名前を つけた（おや 5 字まで・ニックネーム 5 字まで）
  2. ポインタで じかに 指されず、「頭＋ずらし」（セクションの アンカー）で 読まれる文（B3 ほか）
     tw.strings() に入らないので 訳が あっても 英語のまま 出ていた。同じ場所に 日本語を書く（英語より 長くしない）
     a. ルーレット（0x8F93328 の表の うしろ）：さいていの かけきん・コインが たりない・つづけますか・ばんを リセット・とくべつ
     b. ゲームコーナーの はんのう テスト（0x8F868C4 から）：ゲームオーバー・けいひん 4 つ・Aを おす
     c. スロット：ゲームを やめますか
     d. ほかの C の文（とくせいカプセル・ひでんわざの ポケモンは あずけられない・てもちが いっぱい など）
  3. コインの ねだんの「1,000」（B6）
     0x81C07A8（けいひんの こうかんじょ・コインを かう まどの ねだん）：1000 いじょうは 4 けた＋「,」（0xB8）＋3 けた で書く。
     日本語の字では 0xB8 が「・」「.」に見える（日本版ファイアレッドは 区切りなし「1000」）
     → 3 けたを「,」の 上から 書く（0x81C07DE adds r0,r5,#1 → adds r0,r5,#0）。
     文の中の「1,000」は build.load_tr で 区切りを けす
"""
import struct

R = 0x08000000

# ---------------------------------------------------------------- 1. ゲーム内こうかん
TRADES = 0x11C0870
TRADE_SIZE = 0x3C
# (英語の ニックネーム, 英語の おや, おやの せいべつ, 日本語の ニックネーム, 日本語の おや)  ※( )は しゅぞく ⇔ ほしい ポケモン
TRADE_NAMES = [
    ('Dots', 'Kobe', 0, 'ドッツ', 'コウジ'),            # タネボー ⇔ ラルトス
    ('Pluses', 'Roman', 0, 'プラッス', 'ヒロム'),       # プラスル ⇔ バルビート
    ('Seasor', 'Skylar', 0, 'タッツン', 'ソラト'),      # タッツー ⇔ タツベイ
    ('Meowow', 'Isis', 1, 'ニャオニャ', 'アイリ'),      # ニャース ⇔ エネコ
    ('Cheeks', 'Reyley', 0, 'ホッペ', 'レイジ'),        # デデンネ ⇔ アゴジムシ
    ('Glimmer', 'Dontae', 0, 'キラリ', 'ダイチ'),       # ポニータ ⇔ チラーミィ
    ('Dandy', 'Saige', 1, 'ダンディ', 'サキ'),          # トリミアン ⇔ エネコロロ
    ('Sir Leek', 'Elyssa', 1, 'ネギナイト', 'エリサ'),  # カモネギ（ガラル）⇔ ココガラ
    ('Snappy', 'Turner', 0, 'パクパク', 'タクマ'),      # マッギョ（ガラル）⇔ ダグトリオ
    ('Veloce', 'Haden', 0, 'ベローチェ', 'ハヤト'),     # モトトカゲ ⇔ ゴーゴート
    ('Alloy', 'Clifton', 0, 'アロイ', 'ケイタ'),        # ジュラルドン ⇔ セキタンザン
    ('Anchor', 'Norma', 1, 'アンカー', 'ノリコ'),       # ダダリン ⇔ ブロスター
    ('Spike', 'Garett', 0, 'トゲトゲ', 'ガクト'),       # ハリーセン ⇔ パウワウ
]

# ---------------------------------------------------------------- 2. アンカーで読まれる文
# (場所, 英語, 日本語)。日本語は 英語の バイト数 より 長くしない（のこりは FF）
ANCHORED = [
    # a. ルーレット（Emerald の roulette.c。0x8F93328 の 表の 頭から ずらして 読む）
    (0xF9333C, 'Special rate table right now!', 'いまは とくべつ ばいりつの だいです！'),
    (0xF9335C, 'The minimum wager at this table\\nis {FD 02}. Do you want to play?',
     'この だいの さいていの かけきんは\\n{FD 02}まい です あそびますか？'),
    (0xF93398, 'You don’t have enough coins.', 'コインが たりません'),
    (0xF933D8, 'Keep playing?', 'つづけますか？'),
    (0xF9350C, 'The roulette board will be cleared.', 'ルーレットの ばんを リセットします'),
    # b. はんのう テスト（0x8F868C4 から ずらして けいひんを 読む。GAME OVER も 表から 外れていた）
    (0xF868B0, 'GAME OVER\\n\\nFINAL SCORE: ', 'ゲームオーバー\\n\\nスコア: '),
    (0xF868CC, '\\n\\nRARE CANDY!', '\\n\\nふしぎなアメ！'),
    (0xF868DC, '\\n\\nGREAT BALL!', '\\n\\nスーパーボール！'),
    (0xF868EC, '\\n\\nPOKE BALL!', '\\n\\nモンスターボール！'),
    (0xF868FC, '\\n\\nPOTION!', '\\n\\nキズぐすり！'),
    (0xF86908, '\\n\\nPRESS A', '\\n\\nAを おす'),
    # c. スロット
    (0xF9BB10, 'Quit the game?', 'ゲームを やめますか？'),
    # d. ほかの C の文（訳は tr にあるのに 英語のまま だったもの）
    (0xFA948C, 'Would you like to change {FD 02}’s\\nability to {FD 03}?{FC 09}',
     '{FD 02}の とくせいを\\n{FD 03}に かえますか？{FC 09}'),
    (0xFA94C4, 'It might affect {FD 02}’s stats.\\nAre you sure you want to use it?{FC 09}',
     '{FD 02}の のうりょくが かわるかも\\nほんとうに つかいますか？{FC 09}'),
    (0xFAB3C0, 'Cannot send that mon to the box,\\nbecause it knows a HM move.{FC 09}',
     'ひでんわざを おぼえているので\\nボックスに おくれません{FC 09}'),
    (0xFAD19C, 'Your party is full!', 'てもちが いっぱいです！'),
    (0xFAD1B0, 'There is just one Pokémon with you.', 'てもちの ポケモンが 1ぴき しか いません'),
    (0xFA2384, 'Stop trying to teach\\n{FD 03}?', '{FD 03}を\\nおぼえるのを あきらめますか？'),
    (0xFA2410, '{FD 02} learned\\n{FD 03}!', '{FD 02}は\\n{FD 03}を おぼえた！'),
    (0xFA2420, 'Teach {FD 03}?\\nThis will consume one {FD 04}.', '{FD 03}を おしえますか？\\n{FD 04}を 1こ つかいます'),
    (0xFA68A4, 'Teach which Pokémon?', 'どの ポケモンに おぼえさせますか？'),
    (0xFA7888, 'Saving…\\nDon’t turn off the power.', 'レポートを かいています\\nでんげんを きらないで ください'),
    (0xFAAEC8, '{FD 02}’s party', '{FD 02}の てもち'),
    # e. 訳が なかった 文（コードの 定数・頭＋ずらしで 指される。英語版と くらべて 見つけた）
    (0xFA76A4, 'Close Bag', 'バッグを とじる'),                 # gText_CloseBag（頭 0x8FA7660 から）
    (0xFA3058, 'Deselect', 'とりけす'),                         # レンタルの メニュー（かりる・つよさをみる・そのほか の となり）
    (0xFA35B8, '.\\pThese include ', '。\\pさんか できないのは '),  # 「…しゅるいは さんか できません」の つづき
    # バッグの START（ならべかえ）。となりの 文（どりょくち・ダイマックス など）は 訳されていた
    (0xFA941C, 'Sort items how?', 'どの じゅんに ならべますか？'),
    (0xFA95DC, 'Items sorted by {FD 02}!', '{FD 02}の じゅんに ならべました！'),
    # わざマシン・おしえる わざの 表（0xFA2384・0xFA2410 と 同じ 表。日本語は 0xFA6B90〜 の 訳と そろえる）
    (0xFA2298, 'Which move should be\\nforgotten?\\p', 'どの わざを\\nわすれさせたい？\\p'),
    (0xFA2310, '{FD 02} did not learn the\\nmove {FD 03}.', '{FD 02}は {FD 03}を\\nおぼえずに おわった！'),
    (0xFA2330, '{FD 02} forgot {FD 04}.\\pAnd…\\p{FD 02} learned {FD 03}.',
     '{FD 02}は {FD 04}を わすれた\\pそして…\\p{FD 02}は {FD 03}を おぼえた！'),
    (0xFA2354, '{FC 08 20}1, {FC 08 0F}2, and {FC 08 0F}… {FC 08 0F}… {FC 08 0F}… {FC 08 0F}{FC 10 38 00}Poof!\\p',
     '{FC 08 20}1 {FC 08 0F}2の {FC 08 0F}… {FC 08 0F}… {FC 08 0F}… {FC 08 0F}{FC 10 38 00}ポカン！\\p'),
    (0xFA23A0, '{FD 02} is trying to learn\\n{FD 03}.\\pBut {FD 02} can’t learn more\\nthan four moves.\\p'
               'Delete an older move to make\\nroom for {FD 03}?',
     '{FD 02}は あたらしく\\n{FD 03}を おぼえたい…\\pしかし {FD 02}は わざを 4つ\\nおぼえるので せいいっぱいだ！\\p'
     '{FD 03}の かわりに\\nほかの わざを わすれさせますか？'),
    # どうぐを つかったとき（となりの 「げんきに なった」「PPが かいふく」などは 訳されていた）
    (0xFA6A80, '{FD 02} regained health.{FC 09}', '{FD 02}は げんきを とりもどした！{FC 09}'),
    (0xFA6AFC, '{FD 02} woke up.{FC 09}', '{FD 02}は めざめた！{FC 09}'),
    (0xFA6CE4, '{FD 02} learned\\n{FD 03}!{FC 09}', '{FD 02}は\\n{FD 03}を おぼえた！{FC 09}'),
    # クエストの ようすが かわったとき
    (0xFA1EC8, 'active', 'うけた'),
    (0xFA1ED0, 'complete', 'クリアした'),
    (0xFA1EDC, 'The quest ’{FD 02}’\\nis now {FD 03}.', 'クエスト「{FD 02}」を\\n{FD 03}！'),
    # かせきの けんきゅういんの えらぶ まど（special 0x28C、かせきの 表 0x8D6C10 の すぐ あと）
    (0x8D6C3C, 'Cancel', 'やめる'),
    # クエストの メニュー（Journey の quest log。となりの「おわった」「しんこう」「もどる」などは 訳されていた）
    (0xF8589C, 'In progress', 'しんこう'),
    (0xF858A8, 'Completed', 'たっせい'),
    (0xF858B4, 'Quest Log', 'クエスト'),
    (0xF858C0, '{F8 01} Back', '{F8 01} もどる'),
    (0xF858C8, '{F8 00} Objectives   {F8 03} Filter   {F8 01} Close', '{F8 00} もくひょう  {F8 03} えらぶ  {F8 01} とじる'),
    (0xF858F0, '{FD 02}/{FD 03} done', '{FD 02}/{FD 03} たっせい'),
    (0xF8595C, 'Rumors ({FD 02})', 'うわさ {FD 02}'),
    (0xF85988, '{F8 00}Continue', '{F8 00}つづける'),
    (0xF85A04, 'Not done yet.', 'みたっせい'),
    (0xF85A3C, 'Rumors', 'うわさ'),
    (0xF85A44, 'Undiscovered', 'みはっけん'),
    (0xF85A54, '{FD 02} quests', 'クエスト {FD 02}こ'),
    (0xF85A60, 'People need a hand in:', 'てだすけが ひつような ばしょ'),
    (0xF85A78, 'More after new badges', 'バッジを ふやすと ふえる'),
    (0xF85AA4, 'Part {FD 02} of {FD 03}', 'ステップ {FD 02}/{FD 03}'),
    (0xF85AB4, 'Difficulty', 'むずかしさ'),
    (0xF85AC4, '{F8 00} Claim reward!', '{F8 00} ほうしゅう！'),
    (0xF85AD8, 'Return to {FD 02}!', '{FD 02}の もとへ もどる'),
    (0xF85AE8, 'Talk to {FD 02}.', '{FD 02}と はなす'),
    (0xF85AF8, 'Done', 'たっせい'),
    (0xF85B00, 'To do', 'みたっせい'),
    # どうぐづくり（クラフト）の 画面の ボタン
    (0x579C94, 'Add\\nItem', 'どうぐを\\nいれる'),
    (0x579CA0, '{F8 01} Exit', '{F8 01} でる'),
    (0x579CA8, '{F8 04} Craft', '{F8 04} つくる'),
    (0x579CB8, 'Recipe\\nBook', 'レシピ\\nブック'),
]

# ---------------------------------------------------------------- 3. コインの ねだん
COIN_PRICE_FN = 0x1C07A8
COIN_PRICE_LO = 0x1C07DE        # adds r0,r5,#1（「,」の つぎから 3 けた）


def patch(r, enc):
    n = 0
    skipped = []

    # 1. ゲーム内こうかん
    for k, (en_nick, en_ot, gender, jp_nick, jp_ot) in enumerate(TRADE_NAMES):
        o = TRADES + TRADE_SIZE * k
        nick0 = enc(en_nick) + b'\xff'
        ot0 = enc(en_ot) + b'\xff'
        assert bytes(r.src[o:o + len(nick0)]) == nick0 and bytes(r.src[o + 0x2B:o + 0x2B + len(ot0)]) == ot0 \
            and r.src[o + 0x36] == gender, ('こうかん', k, en_nick)
        jn, jo = enc(jp_nick), enc(jp_ot)
        assert len(jn) <= 10 and len(jo) <= 7, (jp_nick, jp_ot)
        # 1 件めの ニックネームは 表の頭（プログラムが 表を指す ポインタ）なので、文の差しかえで「ドット」に なっている
        if bytes(r.d[o + 0x2B:o + 0x36]) != bytes(r.src[o + 0x2B:o + 0x36]) or \
                (k and bytes(r.d[o:o + 13]) != bytes(r.src[o:o + 13])):
            skipped.append('こうかん %d' % k)
            continue
        r.put(o, jn + b'\xff' + bytes(12 - len(jn)), bytes(r.d[o:o + 13]))
        r.put(o + 0x2B, jo + b'\xff' + bytes(10 - len(jo)), bytes(r.src[o + 0x2B:o + 0x36]))
        n += 1
    # 表の うしろ（14 件め）は こうかんでない（名前が ない）
    assert r.src[TRADES + TRADE_SIZE * 13] == 0

    # 2. アンカーで読まれる文
    for off, en, jp in ANCHORED:
        e, j = enc(en), enc(jp)
        assert bytes(r.src[off:off + len(e) + 1]) == e + b'\xff', ('ANCHORED', hex(off), en)
        assert len(j) <= len(e), ('ANCHORED 長い', jp)
        if bytes(r.d[off:off + len(e) + 1]) != e + b'\xff':
            skipped.append('%X' % off)
            continue
        r.put(off, j + b'\xff' * (len(e) + 1 - len(j)), e + b'\xff')
        n += 1

    # 3. コインの ねだん：0x81C07CA movs r3,#0xB8 ; movs r5,r0 ; strb r3,[r0] ; … ; adds r0,r5,#1 ; bl ConvertIntToDecimalStringN
    assert bytes(r.src[0x1C07CA:0x1C07D0]) == bytes.fromhex('b8230500 0370'.replace(' ', ''))
    r.put(COIN_PRICE_LO, b'\x28\x1c', b'\x68\x1c')
    n += 1
    if skipped:
        print('play_b_fixes：もう英語でないので とばした', skipped)
    return n
