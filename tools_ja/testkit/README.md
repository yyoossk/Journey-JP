# 作業用の環境の使い方

このリポジトリを `git clone` して、自分の ROM を `roms/` に 置けば、
ROM の 組み立て・パッチ作り・テスト（ハーネス）・ブログの 作りなおしが できる。
ROM・パッチ（.bps）・組んだ ROM は git に 入れない（`.gitignore`）。

```sh
git clone -b v104 https://github.com/yyoossk/Journey-JP
cd Journey-JP
# roms/ に ROM を 置く（下の 表）
sh tools_ja/setup.sh                 # 道具・よその ソース・テストの ステートを そろえる
python3 -I tools_ja/build.py         # → work/journey_jp.gba
python3 -I tools_ja/make_patch.py    # → work/journey_jp_rev0.bps・work/journey_jp_rev1.bps
```

## 1. 入れるもの

| もの | なにに 使う | Ubuntu・Debian |
|---|---|---|
| python3（3.12 より 新しい もの）・Pillow・numpy | ぜんぶ の 道具 | `apt install python3 python3-pip`、`python3 -m pip install pillow numpy` |
| git・gcc・make・cmake・pkg-config・libpng・zlib | ハーネス（mGBA）・Flips・bps_encode を 組む | `apt install git build-essential cmake pkg-config libpng-dev zlib1g-dev` |
| clang・ld.lld・llvm-objdump | build.py の アセンブル | `apt install clang lld llvm` |
| xz・tar | テストの ステートの 箱 | `apt install xz-utils` |
| node（なくても よい） | make_patch.py で RomPatcher.js でも 確かめる | `apt install nodejs` |
| Noto Sans CJK（Black・Bold・Regular） | ブログの 見出しの 画像（make_blog.py） | `apt install fonts-noto-cjk fonts-noto-cjk-extra`（ほかの 場所なら `JJP_FONT_DIR`） |

`sh tools_ja/setup.sh --check` で、そろっているかと ROM の CRC32 だけを 見られる。

## 2. ROM（`roms/` に 自分で 置く）

| ファイル名 | 中身 | CRC32 | 使う ところ |
|---|---|---|---|
| `roms/journey_v104.gba` | Pokémon Journey v1.0.4（32MB） | 10DC853A | 組み立ての もと（build.py が CRC32 を 確かめる）。テストの 英語版（e4） |
| `roms/journey_v105.gba` | Pokémon Journey v1.0.5 | D7AA5389 | v1.0.5 の 機能・絵（v105_*.py）。テストの 英語版（e5） |
| `roms/fr_jp_rev0.gba` | ポケットモンスター ファイアレッド 初期版 | 3B2056E9 | パッチを 当てる 元（make_patch.py） |
| `roms/fr_jp_rev1.gba` | ポケットモンスター ファイアレッド 後期版 | BB640DF7 | パッチを 当てる 元（make_patch.py） |
| `roms/fr_us.gba` | Pokemon FireRed (USA) | DD88761C | パッチが ことわるかの 確かめ（make_patch.py） |
| `roms/journey.gba` | Pokémon Journey v1.0.1（なくても よい） | E64F66A8 | 前の 版の 道具（scan_text.py・reach.py の 一部・testkit の v104 など） |

`python3 -I tools_ja/check_roms.py` で 確かめられる。

## 3. setup.sh が すること

`sh tools_ja/setup.sh`（`--all` で キットを しらべた ときの ソースも）

1. 道具が あるか 見る（なければ 入れかたを 出して 止まる）
2. ROM の CRC32 を 見る（`check_roms.py`）
3. よその ソースを `ext/` に 取ってくる。URL と コミットは `tools_ja/third_party.txt`
   - いつも：pokeemerald-expansion 1.17.2（`ext/exp117`）・HeartSoul-JP・mGBA 0.10.3・Flips・RomPatcher.js
   - `--all`：pokeemerald-expansion 1.15.2（`ext/exp115`）・FRLG-Plus・FireRed-Gunk-JP（ファイアレッド改良パッチの ソース。https://github.com/yyoossk/firered-gunk-jp）・Journey の 公式の 説明
   - リポジトリの となりに 前の 置き方（`../exp117` など）で 同じ コミットが あれば、取りなおさずに つなぐ
4. 道具を 組む：ハーネス `tools_ja/harness/gbah`（`harness/build.sh`、mGBA を `ext/mgba` で 組む）・`ext/flips/flips`・`work/bps_encode`
5. 組み立てに いる あいだの ファイル：`work/names_dict.json`（`names_dict.py`）。
   `work/gfx_v104/` の 絵は build.py が はじめて 使うときに ハーネスで 展開して 作る（`gfx_cache.py`。ROM の 中身なので git に 入れない）
6. テストの ステートを `work/scratch/` に ひろげる（`tools_ja/testkit/states/restore.sh`）

### 置き場所と 環境変数

| 場所 | 中身 | かえる 環境変数 |
|---|---|---|
| `roms/` | ROM（自分で 置く） | — |
| `ext/` | よその ソースと 道具 | `JJP_EXT` |
| `work/` | 組んだ ROM・パッチ・あいだの ファイル | build.py は `JP_OUT`（出す 先） |
| `work/scratch/` | テストの ステート・画面・ログ・くらべる ROM（もとは `/tmp/<名前>/` に 置いていた もの） | `JJP_SCR` |
| `work/journey_jp.gba` | テストで 使う 日本語版（いまの ROM） | `JJP_ROM` |
| リポジトリ | 道具は 自分の 場所から さがす | `JJP_ROOT`（道具を ほかの 場所に 写して 使う とき） |

道具の 中の パスは ぜんぶ この 変数で 書いてある（`/tmp/...`・`/home/claude/...` は もう ない）。

## 4. 組み立てと パッチ

- `python3 -I tools_ja/build.py` → `work/journey_jp.gba`（CRC32 を 出す。環境変数は README_JP.md の「build.py の環境変数」）
- `python3 -I tools_ja/make_patch.py` → `work/journey_jp_rev0.bps`・`work/journey_jp_rev1.bps`。
  Flips と RomPatcher.js（node が あるとき）で、正しい 版で 同じ CRC32 に なるか、ほかの ROM には ことわられるかを 確かめる
- くらべる 用の「キットの 機能を 1 つ 入れない ROM」：`sh tools_ja/testkit/mkbase.sh [a b c d e f]` →
  `work/scratch/kita_base.gba`〜`kite_base.gba`・`work/scratch/kitf/base.gba`（2 本ずつ 組む。1 本 40 びょう ほど）

## 5. テスト

ハーネス `tools_ja/harness/`（`gba.py` から `gbah` を 動かす）で、英語版と 日本語版に 同じ 入力を して
画面・メモリを ならべて くらべる。画面は `work/scratch/<名前>/shots/` などに 出る。

### おもな テストの 動かしかた

どれも その フォルダに 入って 動かす（`cd tools_ja/testkit/<フォルダ>`）。jp＝`work/journey_jp.gba`、base＝mkbase.sh の ROM

| テスト | 動かしかた | ROM | ステート |
|---|---|---|---|
| kit_a（#60・#16・#5 わざを わすれる） | `python3 t5_forget.py`、`python3 t16_learn.py`、`python3 t60_evo_ab.py` | jp・base（`KITA_ROM`・`KITA_BASE`） | `kita/ss`（ng5 は `final_d/ss`） |
| kit_b（かせき・つり・サファリ・そだてや） | `python3 t_fossil.py`、`python3 t_fish.py kb 2 20 1`、`sh t_dc.sh` | kb＝jp・jb＝base（`JP_ROM`・`KB_BASE`） | `kitb/ss`（`stcopy.sh` で final_c・final_d・final_f から 写す）・`fixb/st` |
| kit_c（ランニングシューズ・ニックネーム・むしよけ） | `python3 t_run.py base jp`、`python3 t_nick.py jp home x` | jp・base（`KC_ROM`・`KC_BASE`） | `final_d/ss`・`final_f/ss` |
| kit_d（HP の 数字・L／R・じょうたいの しるし） | `python3 t_status_jp.py jp ../../../work/journey_jp.gba 名前`、`python3 t_hp.py jp`、`python3 t_lr.py <ROM>` | jp・base（`KD_ROM`・`KD_BASE`） | `final_d/ss`・`kd/ss` |
| kit_e（マスターボール・伝説・チケット・わざマシン） | `python3 t45_mb.py`、`python3 t47_mewtwo.py`、`python3 t51_mystic.py`、`python3 t52_tm.py` | ke＝jp・jb＝base（`JP_ROM`・`KE_BASE`） | `kite/ss`（`FF_DIR`）。mewtwo は play104_c の クリア後 |
| kit_f（バトルタワー・マスタートレーナー・道場） | `python3 t_bt1.py`〜`t_bt8.py`、`python3 t_ms1.py`〜、`python3 -I t_reach.py`（ROM だけ） | jp・base（`KITF_ROM`・`KITF_BASE`） | `kitf/ss` → `final_d/ss` → `play104_c/ss` |
| learnset（わざの表・ポケモンの 絵） | `python3 all_initial.py`、`python3 all_levelup.py`、`python3 all_tables.py`、`python3 t_wild.py`、`python3 t_candy.py`、`python3 gfx_sum.py` | jp・e5・old（`OLD_ROM`、初期値 work/scratch/jp_v102.gba） | `final_d/ss` の home・ng5 |
| v102（たたかいの なかの ヒープ・BOX18） | `python3 mkstates.py jp e4`、`python3 t_oom.py`、`python3 t_faint.py jp act`、`python3 t_null.py`、`python3 t_box18.py jp`、`python3 t_repair.py` | jp・e4（`V102_OLD` で 前の 版も） | `final_d/ss` の map_d81・home → `v102/ss` |
| kit_f の 表を 作りなおす | `python3 -I gen_master.py`（`setup.sh --all` の あと。`MASTER_OUT` で 出す 先） | `roms/journey_v104.gba` | — |
| eng_left（英語の 残りの 直し） | `python3 t_bj.py`、`python3 t_run.py <番地> <名前>` など（eng_left/README.md） | jp | `kite/ss`・`kitb/ss`・`fdx/ss`・`engl/fb` |
| final_d（最終チェック D） | `python3 sweep.py …`、`python3 t_*.py`（f.py に 番地） | jp・e4・e5 | `final_d/ss`・`final_d/sav` |
| reach.py（英語の まま 残った 文） | `python3 -I tools_ja/reach.py --missing` | jp・v1.0.4 | — |

### ステート（`tools_ja/testkit/states/`）

作業で 歩いて 作った ステート（.ss）・セーブ（.sav）を、もとの フォルダごとに xz で かためて 入れてある
（`<フォルダの / を __ に>.tar.xz`。ぜんぶで 約 13MB、ひろげると 約 1.4GB）。中は RAM の 中身だけで ROM は 入っていない。
`setup.sh` が `work/scratch/` に ひろげる。`sh tools_ja/testkit/states/restore.sh final_d__ss` の ように 1 つだけでも よい
（もう ある ファイルは 上書きしない）。テストが 書きこむ フォルダの 一覧は `states/dirs.txt`。

| 箱（work/scratch の 下） | 使う 道具 |
|---|---|
| `final_d/ss`・`final_d/sav` | final_d、kit_b・kit_c・kit_d（final_d/f.py の SS）、blog |
| `kita/ss` | kit_a、blog |
| `kitb/ss` | kit_b、eng_left |
| `kite/ss` | kit_e、eng_left、blog |
| `kitf/ss` | kit_f |
| `kd`・`kd/ss` | kit_d |
| `play104_c/ss`・`play104_c/sav` | kit_f、kit_e の mewtwo、play104_c_lib、bb、fx |
| `fixb/st` | kit_b（t_dc.sh の dcfix_r5dep）、daycare、fixb、blog |
| `fdx/ss`・`engl/fb` | eng_left |
| `final_a/ss`・`final_b`・`final_b/ft`・`final_c/ss`・`final_e/ss`・`final_f/ss`・`final_g/ss`・`final_h/ss`・`final_h/gt` | 通しの 確認 final_*（final_c・final_f は kit_b・kit_c も） |
| `play104_a/st`・`play104_b`・`pb` | 歩いての 確認 play104_*、fixw |
| `v104`・`s`・`sv5`・`sv5/nb` | v1.0.4 への 移しかえ・21 箱 の 試験、harness/play の 道具 |
| そのほか（bagport・bb・colon/s・fixfb_w・fixw・fx・fxscan・gt・jpb・jw/t・sumport・v5u・kitchk/sav・title_logo_gen・blogcap・dcfix） | 同じ 名前の フォルダの 道具 |

ステートを 作りなおす ときは、テストの 道具の `m.save('名前')`（`work/scratch/<フォルダ>/ss/` に 書く）を 使う。
箱に 入れなおす ときは、リポジトリの 上で
`(cd work/scratch && tar -cf - <フォルダ>/*.ss | xz -9) > tools_ja/testkit/states/<フォルダの / を __ に>.tar.xz`。

## 6. ブログ

1. `python3 tools_ja/blog/capture.py [名前 …]` … いまの ROM（`BLOG_ROM`、初期値 `work/journey_jp.gba`）で 画面を とりなおして `tools_ja/blog/img/` に 入れる（`BLOG_NOCOPY=1` なら 入れない）
2. 画面を 見て 確かめる
3. `python3 tools_ja/blog/make_blog.py` → `tools_ja/blog/journey_blog.html`（画像入りの HTML 1 つ。確認用の 値は work/ の ROM と パッチから 出す）

## 7. 作業ごとの 道具（tools_ja/testkit の フォルダ）

- 土台の ハーネス：`tools_ja/harness/`（gbah.c。`build.sh`）。`harness/play/` は 歩く・ワープ・人に 話す などの 道具
- `final_a` `final_b` `final_c_lib` … 通しの確認（final_c_lib/f.py に英語 v1.0.5 の RAM の番地）
- `final_d` … 最終チェック D（ニビ〜タマムシ・機能の画面。sweep.py で マップの 人・看板に 全部 話しかける、t_*.py は 機能ごと）と その直しの 確かめ（t_fd_*.py：せっていの 値・てもちの もちもの・カレー。ctx.py／dump.py は 英語の 文を 指す 表の ばしょと となりの 文・日本語版の 文を ならべる）
- `final_e` `final_g` `final_h` … 最終チェック E・G・H（それぞれの README.md）
- `final_f` … 最終チェック F と その直し（f.py は JP_ROM・FF_DIR の 環境変数で ROM と 作業の フォルダを かえられる。sweep.py＝マップの 人・看板に 全部 話す、t_mc.py＝multichoice を 番号の はんいで 出す、t_mcfix.py＝F1・F2 の えらぶ窓、t_bike.py＝ハナダの じてんしゃや、t_elev.py＝タマムシデパートの エレベーター。ステートは work/scratch/final_f/ss の home など）
- `play104_a_d` `play104_b` `play104_c_lib` … v1.0.4 の歩いての確認（nav2.py に v1.0.4 の RAM の番地）
- `sv5` … ボックス21箱・バッグ・わざマシンの試験（h/ に until・trap を足した gbah）
- `fixw` `fixfb_w` … 説明の窓の幅の点検（descscan）
- `colon` … 字の幅の点検（glyphs.py）、訳しのこしの検索（untr*.py）、multichoice を全部出す（mc.py）
- `fixb` … 英語の文の残り探し、マップに入りなおす（reent.py）
- `fxscan` … 名前のかぶり・英語の残り（scan.py）
- `evocmp` … 進化の表の v1.0.5 との比べ
- `devo` `bb` `gt` … さかさしんか・カモモンズ・ガチャの試験
- `sp` … ROM のあき領域の点検
- `dexchk` … ずかんの おおきさくらべ・けんさく画面の確かめ
- `trw` … トロフィーの説明の幅・ステへんこうの矢じるしの確かめ
- `learnset` … v1.0.3 の 直しの 確かめ（わざの表が v1.0.5 と おなじか：つかまえた ときの わざ・レベルアップ・進化・わざマシン・タマゴわざを すべての ポケモンで、じっさいの 野生の たたかい・ふしぎなアメ、ポケモンの 絵・色。learnset/README.md）
- `v102` … v1.0.2 の 直しの 確かめ（たたかいの なかで てもち・バッグを ひらいて もどる ときの「OUT OF MEMORY」・ヒープの のこり・BOX18 の 重なりと 読みこみでの 消しかた。v102/README.md）
- `nover` … 版の表示を消した所の確かめ（title.py＝タイトル画面と メニューを 英語版と ならべる、hof.py＝殿堂入りの 黒い画面、credits.py＝スタッフロールの 終わりまで。ステートは work/scratch/play104_c/ss/champ1.jp.ss など）
- `daycare` … そだてやの レベル・ねだんの確かめ（r5.py＝5ばんどうろの そだてやに あずけた ステートを作る、r5t.py＝歩数・けいけんちを 入れて 話す、rep.py＝2 ひきの そだてや、mon.py＝ポケモンの 読み書き）。直しは tools_ja/orig_fixes.py
- `kit_a`〜`kit_f` … キットの 機能の 確かめ（上の 表。kit_a・kit_b は README.md も）
- `eng_left` … 英語のまま 残っていた 文の 直し（tools_ja/eng_left.py）の 確かめ（eng_left/README.md）
- `kitchk` … キットの 機能を 英語 v1.0.5 で 見た 道具
- そのほか（p104・v104・jw・sumport・bagport・jpb・fixfa・fx）は v1.0.4 への移しかえのときの試験

古い 作業の 道具には、その ときの ROM（`work/scratch/jpfinal1.gba`・`work/scratch/sv5/full.gba` など）を 使う ものが ある。
いまの ROM で 動かす ときは `JP_OUT=work/scratch/<名前>.gba python3 -I tools_ja/build.py` で 組んで 置くか、
`cp work/journey_jp.gba work/scratch/<名前>.gba` に する。キットの テスト・final_d・ブログは いまの ROM（`JJP_ROM`）を そのまま 使う。
