# v1.0.3 の 確かめ（わざの表・ポケモンの 絵）

直しは `tools_ja/final_a_fixes.py` の 3（Journey の わざの表を 使わず、いつも ポケモンの もとの表＝v1.0.5 と おなじ）と
`tools_ja/ptr_audit_fix.py` の 5（ポケモンの 絵・色の 中の 付けかえを もどす）。

くらべる ROM：jp＝`work/journey_jp.gba`（`JJP_ROM`）、e4・e5＝`roms/journey_v104.gba`・`roms/journey_v105.gba`、
old＝直す 前の 日本語版（`OLD_ROM`、初期値 `work/scratch/jp_v102.gba`。
`git stash` などで v1.0.2 の ソースに して `JP_OUT=work/scratch/jp_v102.gba python3 -I tools_ja/build.py` で 組む。CRC32 CA31112A）。
ステートは `work/scratch/final_d/ss` の home・ng5（`learnset/ss` に 写して 使う）。どれも この フォルダで 動かす。

| 道具 | なにを みるか | v1.0.3（jp）の 結果 |
|---|---|---|
| `lib.py` | てもちの ポケモンを 書きかえて ゲームの 関数を 呼ぶ 小物（v1.0.5 の ポケモンの 形も） | — |
| `python3 all_initial.py [jp e4 old]` | つかまえた ときの わざ（GiveBoxMonInitialMoveset：v1.0.4 0x81EE388、v1.0.5 0x8211004）を すべての ポケモン（1〜0x625）× Lv2〜100 で e5 と、表から 計算した ものと くらべる | ちがい 0（old は 1258 しゅるい） |
| `python3 all_levelup.py [jp old]` | レベルアップ（MonTryLearningNewMoveAtLevel 0x81EE208／0x82111F0）と 進化（MonTryLearningNewMoveEvolution 0x81EDFE4／0x821CE9C）で おぼえる わざ | 21882 ためし ちがい 0（old 1258 しゅるい） |
| `python3 all_tables.py [jp old]` | わざの表を とりだす 関数（0x81ECD10・0x81ECD4C・0x81ECD88）が かえす 表を e5 と、CanLearnTeachableMove（0x81ED9A0）・SpeciesHasEggMove（0x81ED944）が e5 の 表の わざ すべてで 1 か | ちがい 0・0 / 86753（old は レベル 1268・わざマシンなど 1543・タマゴ 225 しゅるい） |
| `python3 t_wild.py` | じっさいの 野生の たたかい（ng5 で setwildbattle）の ニドラン♀・♂・コリンクの わざを old・jp・e5 で | jp ＝ e5（old は どろかけ・どくばり なし・でんきショック なし） |
| `python3 t_candy.py [種族 レベル]` | コリンク Lv3 に ふしぎなアメ → Lv4 で でんきショックを おぼえるか（画面 `work/scratch/learnset/candy.png`） | おぼえる（old は おぼえない） |
| `python3 gfx_sum.py [種族 …]` | ムゲンダイナ・ナマコブシの ステータスの 絵を old・jp・e4 で ならべる（`work/scratch/learnset/gfx_<種族>.png`） | jp ＝ e4 |
| `python3 ptr_v105.py [ROM]` | 文の ポインタの 付けかえ（v1.0.2 は 3963、v1.0.3 は 3961 か所）が、英語 v1.0.5 に 同じ ならびで 残って いないか（ポインタで ない データの 書きかえの うたがい） | うたがい 0（old は 0x8B6BEB4） |
