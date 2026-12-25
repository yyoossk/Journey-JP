# kit_a の確かめの道具（キット #60・#16・#5）

機能は tools_ja/kit_a.py。どれも 新しい ゲームの はじめ（ステート ng5：マサラタウンの 主人公の いえの まえ）から、
入れた ROM（jp）と 入れる前の ROM（base）を ならべて 動かす。

- `build.sh` … work/scratch/kita.gba（kit_a だけ 入れる）と work/scratch/kita_base.gba（kit_a も 入れない）を 同時に つくる（ほかの kit_* は とばす）
- `k.py` … 土台（tools_ja/testkit/final_d/f.py を 使う。ステートは work/scratch/kita/ss、画面は work/scratch/kita/shots）
- `seq.py` … ステートから キーを 押して 画面を ならべる（`SETUP=` で setup.py の 用意）
- `setup.py` … てもちを つくる（cat：キャタピー・コラッタ Lv6 と ふしぎなアメ、rat_battle：やせいの ポッポと たたかう、rat_tm：わざマシン、rat8：おもいだす 用、forget：わすれさせる 用 4 ひき（タマゴ つき））
- `mk_evo.sh`・`mk_learn.sh`・`evo_yn.py` … ng5 から 進化の 画面・バッグの ふしぎなアメ・たたかいの ステートを つくる
- `t60_evo_ab.py` … #60 進化の「わすれさせますか？」で「はい」に して A＋B（直す前は まっくら、直したあと わざを えらぶ 画面）
- `t16_learn.py` … #16 進化・たたかい・バッグの ふしぎなアメ・わざマシン・おもいだす で カーソルが「いいえ」か、A の 連打で わすれないか
- `t5_forget.py` … #5 てもちの メニューの 項目（わざ 4・4・1・タマゴ）、わすれさせる → はい・やめる・いいえ

使い方：`./build.sh` → `./mk_learn.sh` → `python3 t60_evo_ab.py`・`python3 t16_learn.py`・`python3 t5_forget.py`
（ng5 の ステートは work/scratch/final_d/ss/ng5_jp.ss）
