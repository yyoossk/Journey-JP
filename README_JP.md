# Pokémon Journey → 日本版ファイアレッド 再開メモ（2026-12-08 更新）

## 方針（決定済み）
- 中身は Journey v1.0.1 のまま、全部を日本語化した ROM を作る（エンジンは pokeemerald-expansion のまま）
- パッチは .bps を2つ（初期版用・後期版用）。日本版ファイアレッドに当てないと使えない形にする（BPS は元の ROM の CRC32 を持つ。32MB なので .ips は使えない）。2026-12-24 に .xdelta（元の ROM を使わない形）からかえた
- 名前・日本語表示の道具は HeartSoul-JP（github.com/yyoossk/heartsoul-jp、expansion 1.15.2）から使う
  - src/data/pokemon/species_info/*.h：第1〜9世代のポケモン名（日本語済み）
  - src/data/moves_info.h・items.h・abilities.h：技・道具・特性の名前と説明（日本語済み）
  - src/text.c：日本語フォントで表示する変更（AddTextPrinter で japanese = TRUE、GetStringWidth で isJapanese = 1）
  - tools_ja/：翻訳の取り出し・戻しの道具

## 新しいチャットで最初に必要なもの
- ネットワーク（パッケージのインストール）を許可した状態（ARM の逆アセンブラ・コンパイラ、mGBA を入れるため）
- 次の4つの ROM をアップロード
  - Pokémon Journey v1.0.1：33,554,432 バイト、CRC32 E64F66A8（ゲームコード BPRE）
  - ポケットモンスター ファイアレッド 初期版：CRC32 3B2056E9
  - ポケットモンスター ファイアレッド 後期版：CRC32 BB640DF7
  - Pokemon FireRed (USA)：CRC32 DD88761C（Journey の元。パッチの確かめで「当てられない」ことを見るのに使う）
- ソースはこのリポジトリ（github.com/yyoossk/Journey-JP）。改良ごとにプッシュする

## ROM を調べて分かったこと（Journey v1.0.1）
- 使用領域は 0x1F7AAA5 まで（後ろ約 540KB があき）
- 英語の文章：ポインタで指されている文字列が約 20,700 件、約 110 万バイト
- ポケモン名：構造体の中に直接入っている。Bulbasaur が 0xABA760、Ivysaur 0xABA868、Venusaur 0xABA970（1匹 0x108 バイトおき）
- 特性：名前が 0x1C バイトおきに並ぶ（Stench 0xB39320、Drizzle 0xB3933C）。名前 17 バイト＋説明へのポインタ＋数値
- 技の名前（Pound 0x4E9CC8 など）・道具の名前はポインタで指す形（COMPOUND_STRING）
- エンジンには日本語フォントと日本語表示の仕組み（制御コード FC 15）が入っている

## 作業の順番
1. 道具を入れる（逆アセンブラ・コンパイラ・mGBA）
2. text.c の該当関数を ROM の中で探し、日本語フォントで表示するように書きかえる → mGBA で表示確認
3. ポケモン・技・特性・道具の名前と説明を HeartSoul-JP の日本語に差しかえる
4. 会話・メニューの文章を取り出して翻訳 → 戻す（長いものはあき領域へ移してポインタを書きかえる）
5. 画面の確認（新しいゲームから順に）
6. 初期版用・後期版用の .bps を作り、どちらも同じ ROM ができることと、ほかの ROM には当てられないことを確かめる

## このリポジトリの使い方
- `roms/` に次の名前で ROM を置く（ROM は git に入れない）
  - `roms/journey.gba`（Journey v1.0.1）
  - `roms/fr_jp_rev0.gba`（日本版ファイアレッド 初期版）
  - `roms/fr_jp_rev1.gba`（日本版ファイアレッド 後期版）
  - `roms/fr_us.gba`（米国版 FireRed）
- `python3 -I tools_ja/check_roms.py`：ROM がそろっていて CRC32 が正しいか確かめる
- `python3 -I tools_ja/scan_text.py`：ROM の中の英語の文章を数えて `work/text_list.json` に書き出す

## パッチ
- `python3 -I tools_ja/make_patch.py` で work/journey_jp.gba から2つ作る
  | ファイル | 当てる ROM | 元の ROM の CRC32 |
  |---|---|---|
  | `work/journey_jp_rev0.bps` | ポケットモンスター ファイアレッド 初期版（16MB） | 3B2056E9 |
  | `work/journey_jp_rev1.bps` | ポケットモンスター ファイアレッド 後期版（16MB） | BB640DF7 |
- どちらに当てても同じ 32MB の ROM ができる（CRC32 は work/journey_jp.gba と同じ）
- 当て方
  - Flips（Floating IPS）：「Apply Patch」を押す → .bps を選ぶ → 元の ROM を選ぶ → 保存する名前（.gba）を決める。コマンドなら `flips --apply journey_jp_rev0.bps 元.gba 出力.gba`
  - RomPatcher.js（https://www.marcrobledo.com/RomPatcher.js/）：「ROM file」に元の ROM、「Patch file」に .bps を選んで「Apply patch」。ちがう ROM だと CRC32 の所が赤くなる（そのまま当てても正しい ROM にはならない）
- 日本版にしか当てられないしくみ
  - BPS には元の ROM の大きさと CRC32 が入っていて、Flips・RomPatcher.js（チェックあり）はちがう ROM をことわる
  - そのうえ、日本版ファイアレッドと同じデータ（約 2.8MB）は元の ROM から写す形（SourceRead / SourceCopy）で書いているので、チェックを外して別の ROM に当てても正しい ROM にならない
  - 作り手は tools_ja/bps_encode.c（C。6 バイトのハッシュの鎖で、元の ROM と、できる ROM の書いた所からいちばん長い一致を探す）
- make_patch.py の確かめ：Flips（../flips に github.com/Alcaro/Flips を取ってビルド）と RomPatcher.js（../RomPatcher.js、node があるとき）で
  - 正しい版に当てる → work/journey_jp.gba と同じ CRC32
  - もう片方の版・英語版ファイアレッド・英語版 Journey・0 でうめたファイル（16MB・32MB）→ ことわられる
  - チェックを外してもう片方の版に当てる → 正しい ROM にならない

## バグの方針
- ファイアレッドのプログラムのバグは Journey に持ちこまれないので直さない
- Journey と pokeemerald-expansion のバグは、日本語化のあとのテストプレイで見つかったものだけ直す

## 調べて分かったこと（2026-12-07 の続き）
- このチャット環境では pip・GitHub のファイルの直接ダウンロードは使えない。git clone（公開リポジトリ）と、最初から入っている clang（ARM 向けに使える）・ld.lld・llvm-objdump・llvm-mc・cmake・gcc は使える
- 逆アセンブル：`llvm-objcopy -I binary -O elf32-littlearm` で ELF にして `llvm-objdump -d --triple=thumbv4t-none-eabi`
- 文字表示まわり（Journey v1.0.1 の ROM オフセット）
  - 文字の幅を返す関数（日本語なら 8）：0x2B0D84・0x2B0D9C・0x2B0DB4・0x2B0DCC・0x2B0DE8・0x2B0E00・0x2B0E18・0x2B0E30
  - フォントと幅の関数の表（sGlyphWidthFuncs）：0xF81C2C
  - GetStringWidth：0x2B24E0。isJapanese は [sp] に置かれ、0x2B255C の `movs r3,#0`（00 23）で 0 にしている → `movs r3,#1`（01 23）にすれば常に日本語の幅
  - RenderText の中で、TextPrinter の 0x23 バイト目の bit5（japanese）を見て日本語フォントへ分かれる（0x2B051E・0x2B05BC・0x2B05D0・0x2B05E4・0x2B05F8・0x2B063E・0x2B0652 …）
  - 制御コード FC 16（英語へ）：0x2B06D0（bics #0x20）、FC 15（日本語へ）：0x2B06DE（orrs #0x20）
  - 日本語ノーマルフォントの読み出し：0x2B0A52（文字データのポインタは 0x2B0B54 のリテラル）
  - 0x1C8644・0x1C876C にも幅の表を使う関数がある（別の文字幅計算。あとで調べる）
- まだ見つけていない：AddTextPrinter（TextPrinter を作るところで japanese を 1 にしたい）
- 動作確認用に mGBA（github.com/mgba-emu/mgba 0.10.3）を git で取ってきたが、ビルドはまだ（ビルドの許可待ち）

## 進み具合（2026-12-07 夜）
- 済み：テスト用の道具（tools_ja/harness、mGBA 0.10.3）、日本語フォント表示、名前・説明（5,348件）、日本版ファイアレッドの公式の訳（1,413件）
- 翻訳中：tr/src の 56 ファイル → tr/ja（決まりは TRANSLATION_JP.md、確認は tools_ja/check_tr.py）
- Journey は expansion 1.17.2（ROM の 0x204 に RHHEXP 01 11 02）。種族の番号は 1.17.2 と同じ
- エメラルド専用の文章（ポケナビ・テレビ・弟子・ホウエンのマップなど 約35万文字）は使われていないので訳さない

## 組み立て
1. 道具：`sh tools_ja/harness/build.sh`（mGBA と gbah）
2. 参考のソース：`git clone --depth 1 -b expansion/1.17.2 https://github.com/rh-hideout/pokeemerald-expansion ../exp117`、`git clone --depth 1 https://github.com/yyoossk/heartsoul-jp ../HeartSoul-JP`
3. `python3 -I tools_ja/names_dict.py ../exp117 ../HeartSoul-JP`（名前の対応表）
4. `python3 -I tools_ja/fr_align.py` → `python3 -I tools_ja/prefill_fr.py`（公式の訳。すでにある訳は消さない）
5. `python3 -I tools_ja/extract_tr.py ../exp117`（tr/src を作り直す。訳の @@ の場所は変わらない）
6. `python3 -I tools_ja/build.py` → work/journey_jp.gba

## 調べて分かったこと（表示）
- RenderText（0x2B010C）の入口で japanese の bit を立てるフック（0x1F80000）、GetStringWidth 0x2B255C を 01 23 に
- メッセージ欄は 1行 25 文字（26 文字目は ▼ と重なる）
- 種族の表 0xABA760-0x2C-0x108（0x108 おき、名前 +0x2C・分類 +0x1F 各 13 バイト）、特性の表 0xB39304（0x1C おき）
- スクリプトの文章ポインタは 4 バイトそろえでない → tools_ja/romscan.py で全バイトを調べる
- {PKMN} の記号（53 54）は日本語フォントだと「ウエ」になる。é も化けるので訳で消える

## 進み具合（2026-12-07 深夜）
- 翻訳：tr/ja の 56 ファイルすべて終わり（10,930 件を ROM に入れている）。用語は tr/glossary.md
- 画面で確かめた所：タイトル後のメニュー → 設定画面（きのう・ランダマイザー・ナズロック・むずかしさ・チャレンジ）→ オーキドはかせの話 → 主人公の選択 → 名前入力 → ライバルの紹介
- 組み立てで直していること：話し手の 』 を外す、文の最初の1文字を命令に書きこんでいる所（114か所、patch_inline_first_char）、メインメニューの項目（INPLACE）
- 状態を保存したファイルは作業場所だけ（/tmp/s/char.ss など）。新しいチャットでは play のやり方で作り直す

## 次の段階（順番）
1. 名前入力の画面を日本語のキーボードにする（いまは英字だけ）。HeartSoul-JP の src/naming_screen.c の変更（KBCOL_COUNT 16・かなの並び・Ö Ü で ゛゜）を、ROM の中のプログラムに書きこむ
2. まだ英語の所：名前を決めたあとの Yes/No、主人公の選択画面の「Tone:」「Style:」、直せなかった最初の1文字 5 か所（04FE13F・05104FB・0510509・051050E・0510513）
3. tr/glossary.md の「あとで確かめる」を画面で確かめる
4. ゲームを進めて表示を確かめる（攻略の道順を先に調べる）
5. .xdelta（xdelta3 は ../xdelta にソースあり、まだビルドしていない）

## 一時停止（2026-12-07 23:01）
- 済み：名前入力の日本語キーボード（tools_ja/naming_kb.py。ひらがな・カタカナ・英数字の3ページ、゛゜キー、上の帯の説明）
- 残り（次にやること）
  1. 名前入力のページ名の画像（lower／others／UPPER）が英語のまま。gNamingScreenPageSwapUpper/Lower/Others_Gfx（各 0x60 バイト）を「かな」「カナ」「ABC」に描きかえる
  2. 名前を決めたあとの Yes／No、主人公の選択画面の「Tone:」（0x4FC48C 付近）「Style:」（0x51125B 付近）が英語。前のバイトが FF でないため取り出しに入っていない → build.py の INPLACE か、ポインタを探して書きかえ
  3. 最初の1文字を命令に書きこんでいて直せなかった5か所（04FE13F・05104FB・0510509・051050E・0510513）
  4. tr/glossary.md の「あとで確かめる」、ゲームを進めて表示の確認、.xdelta
- テストのやり方：/tmp/play.py（README の play と同じ。harness の GBA で、ステートから押す順番を流して画面写真を並べる）。カーソルのテストは押す時間 6 フレーム以上
- 注意：Journey の gSprites は 0x02004420、gNamingScreen のポインタは 0x020255CC、gMain は 0x03002A90

## 進み具合（2026-12-08）
- 済み：名前入力（ページ名の画像も）、メインメニュー・はい／いいえ、町の名前・道路番号、道具の複数形、ずかんのこわれ（空白で始まるにせの文を外した）
- 済み（戦闘）：最初の戦闘を最後まで日本語で表示（体力ゲージの名前・HP・コマンド・技の欄・「ゆけっ！」・「やせいの」・トロフィーの知らせ）
  - Journey が足したフォント 14・15（11x15）と 16（16x16）には日本語の字がない → FontFunc で FONT_SMALL・FONT_NORMAL に描きかえ（build.py patch_japanese_font）
  - 右寄せの空白 CHAR_SPACER（0x77）は日本語では「ラ」→ 文字として書く所だけ 0x00 に
  - 「Lv」の字 0x34 は日本語では「ゃ」→ F9 05 に（文の頭の 0x34、手持ち画面などのプログラム 4 か所をフック）
  - 文のつなげの展開（movs で1文字目＋文の2文字目から）：patch_inline_strcat。「The wild」と「The opposing」が同じ命令を使う所は ldrb で文から読む
  - 取り出しの決まりで外れる短い文（Go! {FD 05}! など）は tr/manual.txt（英語 → 日本語）
- 済み：.xdelta（`python3 -I tools_ja/make_patch.py`）。xdelta3 は ../xdelta のソースからビルド。Journey の ROM は日本版ファイアレッドとほぼ共通の所がない（rev0 を元にしても 5% しか小さくならない）ので、元の ROM を使わない形で作る → 初期版・後期版のどちらに当てても同じ ROM（両方で CRC 一致を確かめる）。約 21MB
  - → 2026-12-24 に .bps（初期版用・後期版用）へかえた。下の「パッチ」の節を見る
- 道具：`tools_ja/disasm.py ROM 開始 長さ`（llvm-objdump で Thumb の逆アセンブル）、テスト道具に `watch 先頭 終わり` / `wlog ファイル`（メモリへの書きこみを PC つきで記録。どこで文字を書いているか探すのに使う）、`DEBUG_TP=1 python3 tools_ja/build.py`（スプライト用のテキストプリンタを 0x0203F000 に記録。0 ならウィンドウ用）

## 進み具合（2026-12-08 午後）
- 「げ」が全部消えていた：expansion は 0x3A を幅 0 の空白（CHAR_ZWS）として RenderText で読みとばす → beq を消した（0x2B01A0）、折り返しの区切りからも外した
- 数字・英字・「/」「:」（0xA1-0xAA・0xBA-0xEE・0xF0）は英語の字（幅がせまい）で描く。RenderText の入口で次の字を見て japanese の bit を決め、文字の幅の表（0xF81C2C）の関数も同じ決まりにした。HP・PP・時計・ずかん番号が入りきるようになった
- Lv の字：手持ち・バッグなど strh 0xFF34（{LV}+FF）で書く所 4 か所をフック
- 能力の画面・技のくわしい所の見出し（BG の絵）：tools_ja/summary_labels.py。配置図の展開 bl 0x8145D34 を全部（202 か所）あき領域の関数へまわし、決まった配置図のときだけ見出しの所を新しい字の絵（0x180 番〜、VRAM 0x0600B000）にする。字は ROM の中の日本語フォント（0x10BEC34）から描く
- ポインタで指されていない文（構造体・.rodata の中）は INPLACE で書きかえる（能力の画面の下の帯、ずかんのステータス・ぶんぷ ふめい など）
- 道具：テスト道具の watch は書きこんだ時のレジスタ r0-r14 も出す（どこから来た文か追える）

## 残り（2026-12-08）
1. 画像のまま英語：タイプの絵（GRS・PSN・NRM、ずかんの GRASS／POISON）、戦闘の M-INFO、ずかんの見出し（HOENN／SEEN／OWN／NATIONAL、INFO AREA STATS EVO CRY SIZE、メニューの BACK TO LIST など）、コンテストの TOUGH／CUTE・Sheen
2. ずかんの Ht／Wt（2 バイトしか場所がない）、ヤード・ポンドの単位、分類の「たね Pケモン」（{PKMN} の字）
3. ー のあとの改行が CHAR_ZWS（＝げ）になる所（StripLineBreaks）をまだ見つけていない
4. tr/glossary.md の「あとで確かめる」、ゲームを先へ進めて表示を確かめる（攻略を先に調べる）

## 進み具合（2026-12-09）
- 画像の字：タイプの絵 26 種（ずかん 0xC66EF8・能力の画面 0xD19DEC、tools_ja/type_icons.py）、ずかんの みつけた／つかまえた／カントー／ぜんこく（dex_gfx.py）、ずかんのタブ（せつめい・ぶんぷ・のうりょく・しんか・なきごえ・おおきさ、dex_tabs.py）、ずかんの一覧・けんさく・START メニュー（dex_gfx.patch_bg / patch_search）。圧縮された絵はゲーム自身の展開関数をテスト道具の `call` で呼んで取り出し（gfx_cache.py）、LZ77 で入れなおしてポインタを全部つけかえる
- ずかん：メートル法にした（0x20BCEA ほか）、「kg.」の . を外した、分類の空白をなくした（0x1ADD7E）
- 戦闘の M-INFO は絵がスタックの上で組み立てられていて元の絵が見つからないので英語のまま。ずかんの HP/AT などの見出しはゲージと重なるので英語のまま
- 文章：マップのスクリプトからたどれる文（tools_ja/reach.py）を書きかえ対象に加えた。前のバイトが FF でない文・そろっていないポインタ・スクリプトの命令（02/03）のすぐあとから始まる文・プログラムの表から指される文も拾う（textwriter._index）
- スクリプトの loadword（0F 00 ＋ポインタ）で読む文（木・がけ・ジムの再戦など）も書きかえ対象にした
- たどれる文で訳がなかったもの約 470 件を訳した（公式の日本版ファイアレッドの訳があるものはそれを使う）：tr/manual_reach.txt。確かめる道具 `python3 -I tools_ja/check_manual.py tr/manual_reach.txt`
- ナナシマの地名・アスカナのせきしつは日本版ファイアレッドと同じと確かめた。「{FD 00}かい あたった」の英語の複数形 s を外した
- 名前の窓（話し手の表 0xEEB4B0、1485 件・名前つき 243 件）：英語版は文の頭の「Mom: 」を消して窓に「Mom」を出す。日本語は「ママ『」の形なので、表にある文は頭の名前を外す（build.py strip_speaker）
- テストプレイ：1ばんどうろ のフレンドリィショップの店員（キズぐすり をもらう）、目の前が まっくらになって家に戻る所、ママの話とカレー、2ばんどうろ の看板・木（ずつき）まで日本語で表示を確かめた。Journey では 1ばんどうろ の北が そのまま 2ばんどうろ（トキワシティへの道はまだ見つけていない）。2ばんどうろ の北は いあいぎりの木（オブジェクト）でふさがれている
- テスト用の道具：tools_ja/harness/play/nav.py（マップの当たり判定 0x3003DD0 とオブジェクト 0x2003278 から道を探して歩く。野生の戦闘はにげる）。tools_ja/harness/play/ に置いた（walk.py・seq.py・exitdoor.py も）

- テストプレイ（つづき）：トキワシティ（家の出口の行き先を書きかえて移動 play/warpto.py）、ポケモンセンター（回復・パソコン・ボックス）、フレンドリィショップ（かう・うる）、STARTメニュー、せってい、レポート、トレーナーカード、ポケトレ、バッグ、野生の戦闘を日本語で確かめた
- 直した：パソコンのメニュー、メールボックス、ショップの かう・うる、お金を「4960円」の形に、タイプの名前、トレーナーカードの見出し、ポケトレの画面、表から指される短い文（PTR_TEXT）
- ニビジム（キャンプボーイとの戦闘に勝つ、タケシに負けて家に戻る）まで日本語で確かめた
- 直した（つづき）：ショップの MONEY（スプライト 0x10790F8）→「おかね」、トレーナーの しゅるい 106 件（0xC3836C の表、13 バイト）、トレーナーの名前 973 人（Journey の表 0xC41940・FR の表 0xB6556C。FR の人は日本版ファイアレッドの同じ番号の名前、tr/trainer_names*.txt）、戦闘の「しゅるい の なまえ」（0x301020 の NBSP を「の」に）、表から指される文を自動で付けかえ（patch_ptr_auto）
- 絵のまま英語：ボックスの「START INFO」、戦闘の M-INFO・B-INFO（どれも 8 ドットの高さで、日本語の字が入らない）

- テストのやり方（2026-12-09 から）：英語版（元パッチ）と日本語版に同じ入力をして並べる（tools_ja/harness/play/cmp.py。パレット・OAM のちがいも数える）。てもちは superteam.py で レベル100 の6匹（ひでんわざつき）にする。町の人には npcsweep.py で順に話しかける。gymrun.py でジムのいちばん奥の人の前まで行く
- 並べて確かめた所：ニビジム（タケシに勝つ・バッジ）、ハナダ・クチバ・シオン・タマムシ・セキチクの町の人、フレンドリィショップ、きのみの店、ずかん、てもち・つよさをみる
- 直した（並べて見つけたもの）：負けたときのせりふの空白が「の」に化ける（NBSP）、せいかく Hardy、能力の画面の「おぼえる」が A の絵に重なる、お金の「,」、ずかんの まだ つかまえていない ポケモンの たかさ・おもさ
- 静的チェック（別の処理）：「+」が「ん」に化ける 40 件、「。」45 件、グッズの説明の改行、「-」だった文の見直し（30 件を訳した）。報告は /tmp/gfx/static_report.md・dash_report.md（作業用）
- かんたん会話のせりふ（バトルフロンティア・テント・トレーナータワーなどのトレーナー）：英語の単語を並べただけでは日本語にならないので、6 語の並びごとに日本語の文を tr/easychat.tsv（1434 件）に書き、ConvertEasyChatWordsToString（0x1568E4）の入口で同じ並びなら日本語の文を写す（build.py patch_easychat）。英語のまま残っていた単語（I・A・I am など 21 語）も訳した
- 道具「Iron」→ブロムヘキシン、バッジ「Forestbadge」→フォレストバッジ（PTR_TEXT）
- 道・ダンジョン 212 マップの人に話しかけた画面（1151 種）を見直した

- 2026-12-10：英語版と並べて全エリアを歩いてテストプレイ（マサラ〜四天王・殿堂入り・エンディング、サイクリングロード、サント・アンヌ号、ハナダのどうくつ など）。日本語版だけ固まる不具合 3 つ（21ばんすいどう、そらをとぶ、サント・アンヌ号）を直した。原因は文章ではない表やスクリプトのバイトをポインタとまちがえて付けかえていたことで、textwriter でマップのヘッダー・ポインタの表を外し、tools_ja/script_guard.py でスクリプトをたどって守るようにした
- 道具・わざ・コンテストわざの説明を 2 行に（tr/desc2.tsv・move_desc2.tsv・contest_desc2.tsv）、かんたん会話以外の表示の直し（battle_fixes・more_gfx・dex_fixes・summary_fixes・summary_fixes2・summary_fixes3・form_fixes・party_ability_gfx）、トレーナーのポケモンの性格値を英語版と同じに、短いページが飛ばされる所 59 か所

- 2026-12-10（続き）：ポケトレ・クラフト・わざを おもいださせる画面・バッグの SELECT・ボックス名など残りの英語と表示の直し（dexnav_fixes・misc_fixes・final_fixes・bag_gfx・bag_info_fixes）。英語版と日本語版で値がちがうポインタ 1808 か所を全部しらべ、文でない所への付けかえ 8 か所を ptr_audit_fix で英語版にもどした。名前の辞書から「?????」のような字のない英語を外した（きのみの表をこわしていた）

## 残り（2026-12-09）
1. ゲームを先へ進めて表示を確かめる（トキワシティ・ポケモンセンター・ショップ・パソコン。攻略を先に調べる）
2. tr/glossary.md の「あとで確かめる」の残り（画面で見る必要があるもの）
3. 済み：StripLineBreaks（ー のあとの改行を CHAR_ZWS にする）は道具を拾ったときの説明の窓で使われる（0x1F8D30 にその場で入っている）。「ココナッツカレーげ」と出ていたので空白にした
