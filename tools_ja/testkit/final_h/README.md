# final_h（最終の もどり確認、ROM CRC 494AEBF1）

- f.py … final_d/f.py の写し（日本語版 work/journey_jp.gba、出力 work/scratch/final_h）。reenter()：前の ROM の ステートを 読んだら 今の マップに 入りなおす
- mc.py … colon/mc.py の 出力先を work/scratch/final_h/mc に（`ROM=<rom> python3 mc.py TAG 0 80`）
- trophy_w.py … トロフィーの 表（0x4B26E0〜、20 バイト×47）の 説明の 行の 幅を GetStringWidth（字体 0）で はかる（`python3 trophy_w.py ROM 0 104`）。窓に 入るのは 104 ドットまで（「かくれた どうぐを さがす」104 は 入る）
- t_craft / t_cur / t_q / t_dn / t_se / t_menu / t_feat（ポケトレ・トロフィー）/ t_trophy2（トロフィーの 下の方）… 機能の画面（日本語版と 英語 v1.0.5 を 並べる）
- t_prize.py … ゲームコーナーの けいひん 3 売り場の 一覧を 下まで・くじ 4 台（tools_ja/testkit/gt/one.py を使う）
