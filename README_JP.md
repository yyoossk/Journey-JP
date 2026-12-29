# Pokémon Journey → 日本版ファイアレッド 日本語化（2026-12-24 更新）

## 方針（決定済み）
- もとにするのは **英語版 Journey v1.0.4**（`roms/journey_v104.gba`、CRC32 10DC853A）。その上に **v1.0.5 の機能をすべて足す**
- 新しい版が出ても、そのたびに作り直して移しかえることはしない。新しい版の機能は あとから足す
- エンジンは pokeemerald-expansion 1.17.2 のまま。名前・説明の日本語は HeartSoul-JP（github.com/yyoossk/heartsoul-jp）と公式の日本版ファイアレッドの訳を使う
- バグの方針：ファイアレッドのプログラムのバグは持ちこまれないので直さない。Journey・expansion の元のバグはそのまま（下の「元のゲームのバグ」）。日本語版だけで起きる不具合は直す

## ROM（git には入れない。`roms/` に置く）
| ファイル | 中身 | CRC32 |
|---|---|---|
| `roms/journey_v104.gba` | Pokémon Journey v1.0.4（もと、32MB） | 10DC853A |
| `roms/journey_v105.gba` | Pokémon Journey v1.0.5（くらべる用） | D7AA5389 |
| `roms/fr_jp_rev0.gba` | ポケットモンスター ファイアレッド 初期版 | 3B2056E9 |
| `roms/fr_jp_rev1.gba` | ポケットモンスター ファイアレッド 後期版 | BB640DF7 |
| `roms/fr_us.gba` | Pokemon FireRed (USA)（パッチの確かめ用） | DD88761C |
| `roms/journey.gba` | Pokémon Journey v1.0.1（前の 版の 道具だけ。なくても よい） | E64F66A8 |

build.py は journey_v104.gba の CRC32 を確かめ、ちがえば止まる。

## 作業用の環境（くわしくは tools_ja/testkit/README.md「作業用の環境の使い方」）
- このリポジトリを clone して `roms/` に ROM（上の 表）を 置けば、組み立て・パッチ・テスト・ブログの 作りなおしが できる
- `sh tools_ja/setup.sh`：道具の 確かめ、よその ソース（pokeemerald-expansion 1.17.2・HeartSoul-JP・mGBA 0.10.3・Flips・RomPatcher.js。コミットは tools_ja/third_party.txt）を `ext/` に、ハーネス gbah・Flips・bps_encode を 組む、`work/names_dict.json` を 作る、テストの ステート（tools_ja/testkit/states/）を `work/scratch/` に ひろげる
- `ext/`・`work/`・`roms/` は git に 入れない。場所は 環境変数 `JJP_EXT`・`JJP_SCR`・`JJP_ROM` で かえられる

## 組み立て
1. `sh tools_ja/setup.sh`（はじめの 1 回）
2. `python3 -I tools_ja/build.py` → `work/journey_jp.gba`
3. `python3 -I tools_ja/make_patch.py` → BPS パッチ 2 つ（下）

### build.py の環境変数
| 変数 | 働き |
|---|---|
| `JP_SKIP=名前,名前,…` | main() の部分（step の名前）をとばす。知らない名前なら一覧を出す（試し用。とばした ROM は配らない） |
| `JP_OUT=パス` | 出す先を変える（同時に何本も作るとき） |
| `JP_TRACE=1` | 動かす部分の名前を順に出す（どこで止まったか見るとき） |
| `JP_NO_BOX21=1` | 21 箱を入れない ROM を作る（くらべる用） |

## パッチ（tools_ja/make_patch.py）
| ファイル | 当てる ROM | 元の CRC32 |
|---|---|---|
| `work/journey_jp_rev0.bps` | ファイアレッド 初期版（16MB） | 3B2056E9 |
| `work/journey_jp_rev1.bps` | ファイアレッド 後期版（16MB） | BB640DF7 |
- どちらに当てても同じ 32MB の ROM（work/journey_jp.gba と同じ CRC32）
- 日本版ファイアレッドにしか当てられない：BPS が元の ROM の大きさと CRC32 を持ち、日本版と同じデータ（約 2.8MB）は元の ROM から写す形（SourceRead／SourceCopy）で書く。チェックを外して別の ROM に当てても正しい ROM にならない
- 作り手は tools_ja/bps_encode.c。make_patch.py は Flips（ext/flips）と RomPatcher.js（ext/RomPatcher.js、node があるとき）で、正しい版で一致・もう片方の版・英語版・0 のファイルではことわられることを確かめる

## あき領域（tools_ja/reclaim.py）
- プログラム用 CODE：0x1FF0400〜0x2000000。データ用 DATA：0x11E47A8〜0x1235FB8（トレーナーのスライドの表。全部 0 で、読む 7 か所を movs r3,#0 にして空ける）。v1.0.4 が使う 0x1FF03BC〜0x1FF03DC にはさわらない
- reclaim.collect：日本語化が終わったあと（v1.0.5 の機能を足す前）に、別の所へ移した英語の文と、同じ所に書いて短くなった余りを あきにする（約 310KB、9600 区間）。区間の中を指すポインタ（そろっていない所も）、「頭＋ずらし」の読み方、音の波形、スクリプトの命令のそばは外す
- そのあとの tw.alloc・alloc_raw・r.add_code は あき → DATA → CODE の順に使う。`r.add_code(near=)` で bl が届く所に、`r.long_bl` で届かない bl に中つぎ。最後に あきを指す所がないか reclaim.final_check で確かめる

## v1.0.5 の機能（tools_ja/v105_*.py）
しらべた結果は work/v105_features.md。番地はすべて v1.0.4。
| モジュール | 足すもの |
|---|---|
| v105_data | データ・スクリプト：野生の出現、なつき進化、あいぼうの進化・メルタン、ショップ（スプレー・メガストーン・わざマシン27）、ひかるおまもり、コイン、ガラルの化石などの景品、タマゴわざ（第8・9世代・Legends Z-A 分 222）、進化の表、殿堂入りの画面（黒い背景・せいせき） |
| v105_code | プログラム：新しいゲームの「きのう」（いろちがい 1/128・1/8、なつきど x1〜x8、きせきで しんかどめ、オートセーブ 500／1000／2000ほ）、ゲーム中の せってい の オートセーブ、わざマシン197〜226（道具 1016 こ）、ゴージャスボール（こたいち 3 つ 31）、野生のレベル合わせを setwildbattle・化石にも、STARTメニューの SELECT で「たびの まとめ」、赤い画面（AssertF）を出さない、てもちの持ち物入れかえの色こわれの直し、道具ランダマイザーの まき |
| v105_wild | ゲーム中の せってい「やせい しゅつげん」に 3 つめの値「オフ」 |
| v105_fly | そらをとぶ を Journey の地図 1 つに（てもちの画面からも） |
| v105_gacha | ゲームコーナーの くじ 4 台（パラドックス・ウルトラビースト・まぼろし・でんせつ）と けいひんの こうかんじょ 3 売り場 |
| v105_battle | チャレンジ「さかさしんか」（トレーナー戦だけ・あいても）と「カモモンズ」、きずなへんげ（サトシゲッコウガ）、ステへんこう（Stat Editor）の画面 |
| v105_save | バッグ どうぐ 220・わざマシン 226、PC のボックス 21 箱（tools_ja/boxes21.c） |
| v105_ui | STARTメニューを剣盾ふう（v1.0.5 の絵とパレット、「SELECT まとめ」） |

## セーブの形（v1.0.4 から変わった）
- PC のボックス 21 箱：箱の中のポケモンは 64 バイトに詰めて持つ（コンテストの値・チャンピオン以外のリボン・ダークの印・ニックネームの 11・12 文字めを落とす。名前入力は 10 文字まで）。置き場所は PokemonStorage・SaveBlock1 の ひみつきちの所・EWRAM の末尾（保存は 31 区画）・ヒープの頭（30 区画）。箱の番号は 0〜13・15〜21（14 は てもちの印）
- バッグ：どうぐ 220 こ、わざマシン 226 こ（SB1+0x1A94・+0x36A4 から後ろをのばす。v1.0.5 と同じ）
- **古いセーブ（これまでの日本語版・英語版）は読めない**

## テスト（tools_ja/testkit/README.md）
- ハーネス `tools_ja/harness/`（gbah）で、英語版と日本語版に同じ入力をして画面・メモリを並べてくらべる
- testkit には作業ごとの道具（通しの確認 final_a／final_b／final_c_lib、歩いての確認 play104_*、21 箱・バッグの試験 sv5、字の幅 colon、進化の表 evocmp、さかさしんか・カモモンズ・ガチャ devo／bb／gt など）。ステートは tools_ja/testkit/states/ に xz で 入れてある（setup.sh が work/scratch/ に ひろげる）。ROM・画面は 入れていない。中の パスは 環境変数（JJP_ROOT・JJP_SCR など）で 書いてある
- `python3 -I tools_ja/reach.py --missing`：マップのスクリプトからたどれる文で英語のまま残ったものの一覧
- テストの記録：work/play104_*.md・final_*.md

## 元のゲームのバグ（そのまま）
work/v104_orig_bugs.md（v1.0.1 で見つけたものが v1.0.4 に残っているか）：
- 残っている：シルフカンパニー・ロケット団のアジトに入れない（作者は「今後の更新で」）、取れない道具ボール 4 つ（1・5・15ばんどうろ、トキワシティ）、12ばんどうろ のゲートの入口が水の上
- 直っている：四天王の入口、13ばんどうろ の看板、四天王に負けるとタイトルにもどる
- 育て屋の「?1」：v1.0.1 の日本語版だけの不具合（1 文字目を命令に書きこむ形の見のがし、work/jp_only_bugs.md）。v1.0.4 では起きない。英語版でもしゅぞくを書きかえたテストでは「?1」が出る

## 作業の記録
- 〜2026-12-10：v1.0.1 で日本語化（文 約 1 万件・名前・説明・絵の字・かんたん会話・名前入力）と全エリアのテストプレイ。12-10 に もとを v1.0.4 へ移した
- 2026-12-24
  - パッチを .xdelta から .bps（初期版用・後期版用）にかえた
  - v1.0.5 の変更点をしらべ（work/v105_features.md）、v105_* で全部の機能を足した（上の表）
  - あき領域をふやした（reclaim.py、約 310KB）
  - 21 箱（つかまえたら となりの箱へ・ループ・名前 10 文字）、カモモンズの止まる不具合、さかさしんかを v1.0.5 と同じに
  - テストプレイ B・最後の確認 A／B の直し：ゲーム内こうかんの おや・ニックネーム、英語のまま残った文、字の幅（日本語の字も幅だけ進める）、ボックス・ステータス・上の帯の重なり、あいぼうの ピカチュウ・イーブイの石の進化、ずかんの わざの一覧、リーフ・キョウヘイ など
  - テスト用の道具を tools_ja/testkit に入れた

## v1.0.2（2026-12-29、CRC32 CA31112A）
- バグ報告：イワヤマトンネルの トレーナー戦で てもちを ひらいて もどる（いれかえ・そのまま もどる・ひんしの いれかえ）と
  「SRC/MALLOC.C:183: SRC/DECOMPRESS.C:958: OUT OF MEMORY TRYING TO ALLOCATE 11312 BYTES」で 止まる
  - わけ：21 箱（v105_save）の 20・21 箱め（phys 19・20、3840 バイト）を ヒープの 頭に おいて、ヒープ（gHeap）を 0x1C100 → 0x1B200 に けずっていた。
    たたかいで てもち・バッグから もどるとき たたかいの 絵を 作りなおすので、英語版でも のこりは 0x788 バイトしか ない（いちばん 大きい あき 0x33C8 に 0x2C30 の 展開の 入れ物）。
    日本語版は 0xF00 すくないので 入らない（洞窟でも 外でも、野生でも トレーナーでも、ダブルでも 起きうる。バッグから もどる ときも 同じ）
  - EWRAM には 3840 バイトの あきが もう ない（0x0203DC00〜 は ビュー・22 箱め・キットで うまっている）。
    → `tools_ja/v102_fixes.py`：たたかいの はじめ（AllocateBattleResources 0x80E8F04）で、通信対戦の ときしか 使わない
    gLinkBattleSendBuffer・gLinkBattleRecvBuffer（0x1000 ずつ）を、BATTLE_TYPE_LINK で ない ときは とらない（NULL）。
    たたかいの なかの のこりは 英語版より 0x1120 バイト 多く なった（0x18AB）
  - 同じ たぐいの 不具合：kit_d の あいての HP の 数字の 入れ物（FOE_BUF 0x0203F600〜0x0203F83F）が 21 箱の BOX18（phys 18 ＝ ボックス19、0x0203EF80〜0x0203F6FF）の
    27〜30 ばんめに 重なっていて、たたかう たびに 絵の データが 書かれていた → FOE_BUF を 0x0203F700 へ（kit_d.py）。
    セーブされて しまった ものは 読みこみ（Box21_LoadWrap）で 消す（boxes21.c の repair_box18：ことばの 番号 +0x12 が 1〜7 で ない もの）
  - 確かめ：`tools_ja/testkit/v102/`（README.md）

## v1.0.1（2026-12-27、CRC32 71B5DA50）
- バグ報告の 直し 2 つ：`tools_ja/v101_fixes.py`（build.py の いちばん 最後に 呼ぶ。「LゅA」→「LでA」、L・R で 開いて とじた あと 人が 止まったまま）
- 足す プログラムは あきの いちばん 後ろに 置くので、v1.0.0 の ROM（F93D9E25）に この 直しだけを 当てて 作った：`python3 tools_ja/v101_fixes.py v1.0.0.gba work/journey_jp.gba`。始めからの 組み立て（roms/journey_v104.gba が いる）では まだ 確かめていない
- 確かめ：`python3 tools_ja/testkit/v101/t_freeze.py ROM`
