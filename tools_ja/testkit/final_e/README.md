# final_e（最終チェック E とその直しの テストの道具）

- f.py・sweep.py・strip.py・mapl.py：最終チェック E の人の道具（f.py は 変数の場所 SaveBlock1+0x1390 を 直したもの）。
  ROM・ステート・画面の場所は 環境変数 JP_ROM・FE_SS・FE_SH・FE_SAV で かえられる（ないときは work/scratch/final_e/ のまま）
- check_spk.py：会話の 話し手「なまえ『」を 英語の「Name:」と くらべ、トレーナーの 名前（tr/trainer_names*.txt。ふたごは「AとB」を わけて）と ちがうものを 出す
- check_spk_script.py：ROM の trainerbattle（5C ?? 00 番号）から トレーナーの 番号と 文を むすび、その文の 話し手が そのトレーナーの 名前と 合うか
- check_spk_body.py：ふたごの 名前が 文の なか（「〜と いっしょに」など）でも 合っているか
- t_e.py：ふたご 3 組・うきわガール 2 人に 話しかけて 戦闘の はじめまで（画面）
- t_e2.py：ふたご 3 組の 文を ぜんぶ msgbox で 出す
- t_ash.py：サトシ（クラス「ポケモンマスター」）の 戦闘の はじめ
