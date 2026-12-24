"""英語のまま 残っていた 文の 直し（Journey v1.0.4 の場所）。

  build.py から  eng_left.patch(r, enc, alloc_raw, tw)  で呼ぶ（キットの あと、ptr_audit_fix の 前）。
  書きかえる所は、どれも v1.0.4 の英語版（r.src）の 文と いまの中身（r.d）を確かめてから、その場所に 書く
  （日本語の 文の ほうが 短いので、のこりは FF で うめる）。

  英語の 残りの 点検（reach.py --missing）に かからなかった わけ（reach.py の 5)・6) で 見つけるように した）：
    A. C の プログラムから だけ 呼ばれる スクリプト（ScriptContext_SetupScript(EventScript_…) の 定数）。
       点検は マップ・std スクリプトから たどれる 所 だけを 見ていた
         1. むしよけが きれて バッグに もう ない とき（UpdateRepelCounter → EventScript_SprayWoreOff 0x841AF3D
            → loadword 0x841B007）「{FD 02}’s effect wore off…」
         2. ポケトレ（DexNav）で さがしている ポケモンが 見つからない とき（0x812B15A → 0x843EFA2）
         3. チートコードを まちがえた とき（0x8100A0C → 0x843F4DE、special 0x2A5・0x2A6 の あと）
    B. 「基準の アドレス ＋ ずれ」で 指す 文（定数は 文の アドレス そのものでは ない ので、ポインタを
       さがす 点検に かからない。naming_kb の 上の帯・殿堂入りの 文と 同じ 作り）
         4. シーギャロップの 行き先の「Other」（0x82298B8：r9 = 0x8F953DC、adds r2,#0x30 → 0x8F9540C）
         5. ゲームコーナーの ブラックジャックの 上の帯「{DPAD}PICK {A}SELECT {B}EXIT」（0x817DAE8：
            r6 = 0x879CCA4 ＋ 0x6C）
         6. サバイバルどうじょうの きろくの 画面（special 0x2B3。0x8FA7C28〜：見出しと 列の 名前、
            「Camomons」の 行（ほかの 3 行は 訳して あった））
         7. つりの ミニゲーム（つりバー）の「Do you want to let this one go?」（0x8170098：r7 ＋ 8）と
            「{FD 01} reeled in a POKéMON!」（0x81702F8：r5 ＋ 0x20）
         8. 「Throw away this {FD 02}?」（0x81D4F22：表 ＋ 0x3C。すてた あとの 文は 訳して あった）
         9. ファンクラブの 人が 話す トレーナーの 名前（BufferFanClubTrainerName 0x828247C。つうしんの きろくが
            ない ときの「Lt. Surge」「Koga」：0x91CCAA0 ＋ 0x10・0x1C）→ 日本版と 同じ マチス・キョウ
    C. となりの 文は 訳されて いる のに、1 つだけ 英語の まま（「’」「.」「!」だけ 日本語の 字に かわって いる
       ことが あり、英語版と バイトが ちがうので「訳した」と みなされていた）
        10. もらいものの「{FD 01} received ¥{FD 02}!」（0x8190980。ほかの 4 つは 訳して あった）
        11. ふしぎなおくりものの 画面の 見出し「Mystery gift」（0x81BBBF0。e-Reader の ほうは もとから 日本語）
        12. てもちの 画面の 説明「Don’t have」（0x8FAB014 の 表。「もってる」の 反対）
"""

R = 0x08000000


def patch(r, enc, alloc_raw=None, tw=None):
    n = 0

    def fix(t, en, jp, ref=None):
        """t の 英語の 文（en）を その場所で jp に する。ref が あれば その 4 バイトが t を 指して いることも 確かめる"""
        nonlocal n
        e = enc(en, jp=False)
        assert bytes(r.src[t:t + len(e) + 1]) == e + b'\xff', ('eng_left: 英語版と ちがう', hex(t), en)
        cur = bytes(r.d[t:t + len(e) + 1])
        assert cur[-1] == 0xFF, ('eng_left: いまの 中身の 長さが ちがう', hex(t), cur.hex())
        # いまの 中身：英語版の まま か、記号だけ 日本語の 字に かわった もの（英字は 同じ 場所に 同じ バイト）
        assert all(c == d for c, d in zip(cur, e) if 0xBB <= d <= 0xEE), ('eng_left: もう 書きかえて ある', hex(t), cur.hex())
        if ref is not None:
            import struct
            assert struct.unpack_from('<I', r.d, ref)[0] == R + t, ('eng_left: 指して いない', hex(ref), hex(t))
        if tw is not None:
            assert not tw._gone(t, t + len(e) + 1), ('eng_left: あきに した 所', hex(t))
        j = enc(jp)
        assert len(j) <= len(e), ('eng_left: 入らない', hex(t), jp)
        r.put(t, j + b'\xff' * (len(e) + 1 - len(j)), cur)
        n += 1

    # A. C の プログラムから だけ 呼ばれる スクリプトの 文（となりの 0x841B040「…の こうかが きれた…」と 同じ 言い方）
    fix(0x41B007, '{FD 02}’s effect wore off…', '{FD 02}の こうかが きれた…', ref=0x41AF71)
    fix(0x43EFCF, 'It couldn’t be found nearby.\\nTry looking in a different area!',
        'ちかくには みつからなかった\\nべつの ばしょで さがして みよう！', ref=0x43EFA4)
    fix(0x43F5A3, 'That code doesn’t seem to work…\\nCheck the code and try again.',
        'その コードは つかえない ようです…\\nたしかめて もういちど いれてください', ref=0x43F523)
    # B. 基準の アドレス ＋ ずれ で 指す 文（ポインタが ないので かならず その場所に 書く）
    fix(0xF9540C, 'Other', 'そのほか')
    fix(0x79CD10, '{F8 0A}PICK  {F8 00}SELECT  {F8 01}EXIT', '{F8 0A}えらぶ  {F8 00}けってい  {F8 01}やめる')
    fix(0xFA7C28, 'Survival Dojo records', 'サバイバルどうじょうの きろく')
    for t, en, jp in ((0xFA7C44, 'Best', 'さいこう'), (0xFA7C50, 'Last', 'ぜんかい'), (0xFA7C60, 'Attempt', 'きろく'),
                      (0xFA7C58, 'Total', 'かった'), (0xFA7C68, 'Wins', 'かいすう')):
        fix(t, en, jp)
    fix(0xFA7C80, 'Camomons', 'カモモンズ', ref=0xFA7C7C)      # 行の 名前の 表（シングル・ダブル・さかさ は 訳して あった）
    fix(0x710764, 'Do you want to let this one go?', 'この ポケモンを にがしますか？')
    fix(0x7107FC, '{FD 01} reeled in a POKéMON!{FC 09}', '{FD 01}は ポケモンを つりあげた！{FC 09}')
    fix(0x9BBBD8, 'Throw away this\\n{FD 02}?', 'この {FD 02}を\\nすてますか？')    # 0x8FA68D8 の 訳と 同じ
    fix(0x11CCAB0, 'Lt. Surge', 'マチス')
    fix(0x11CCABC, 'Koga', 'キョウ')
    # C. となりは 訳して あった 文
    fix(0x8D6D0C, '{FD 01} received ¥{FD 02}!', '{FD 01}は {FD 02}円を てにいれた！', ref=0x190980)
    fix(0xFA25F0, 'Mystery gift', 'ふしぎなおくりもの', ref=0x1BBBF0)
    fix(0xFA6550, 'Don’t have', 'もってない', ref=0xFAB014)
    # D. どこで 出るか 画面では 確かめて いない もの（読む 所は 基準＋ずれ・表。出ても こまらない 日本語に して おく）
    #   エメラルドの テレビ（ファンクラブの 番組の 点・ゲーマーの 番組）：表 0x923DF54〜・0x923E040〜
    for t, en, jp in ((0x123DF68, 'Excellent', 'さいこう'), (0x123DF74, 'Very good', 'とても いい'), (0x123DF80, 'Good', 'いい'),
                      (0x123DF88, 'So-so', 'まあまあ'), (0x123DF90, 'Bad', 'わるい'), (0x123DF94, 'The worst', 'さいてい'),
                      (0x123E070, 'Slots', 'スロット'), (0x123E078, 'Roulette', 'ルーレット'), (0x123E2B4, 'jackpot', 'おおあたり')):
        fix(t, en, jp)
    #   ポロックを あげる 画面（0x829EB3A：じょうたいの 名前（かっこよさ など。もう 日本語）の うしろに つなぐ）
    fix(0x1245A28, 'was enhanced!', 'が あがった！')
    fix(0x1245A38, 'Nothing changed!', 'なにも かわらなかった！')
    fix(0x1245A4C, 'Nature/', 'せいかく／')
    fix(0x1245B10, ' gets a {55 56 57 58 59}?', 'に ポロックを あげますか？')
    #   きろくの 回数・時間（0x8163A2C〜：表 0x86FF180 ＋ ずれ、0x8562CD8 の 表）
    fix(0x6FF1A0, ' time(s)', ' かい')
    fix(0xFA42C0, ' time(s)', ' かい', ref=0x562CD8)
    fix(0x6FF1AC, '99 times +', '９９かい いじょう')
    fix(0x6FF1B8, '1 minute +', '１ぷん いじょう')
    fix(0x6FF1C4, ' seconds', ' びょう')
    #   わざの タイプの 言いかえ（gTypesInfo の .generic、0x852F7E4 ＋ 40×タイプ ＋ 0xD。0x8095C02・0x8096312 が 読む）
    #   「a fire move」→「ほのおタイプの わざ」（タイプの 名前は もう 日本語で ＋4 に ある）
    for k in range(21):
        o = 0x52F7E4 + 40 * k
        en_b = bytes(r.src[o + 0xD:o + 0x1E]).split(b'\xff')[0]
        name = bytes(r.d[o + 4:o + 0xD]).split(b'\xff')[0]
        jp_b = enc('わざ') if k == 0 else name + enc('タイプの わざ')
        cur = bytes(r.d[o + 0xD:o + 0xD + len(en_b) + 1])
        assert cur[-1] == 0xFF and all(c == d for c, d in zip(cur, en_b) if 0xBB <= d <= 0xEE), ('eng_left: タイプ', k)
        assert len(jp_b) <= len(en_b) and name and name[0] < 0xBB or k == 10, ('eng_left: タイプの 名前', k, name.hex())
        r.put(o + 0xD, jp_b + b'\xff' * (len(en_b) + 1 - len(jp_b)), cur)
        n += 1
    return n
