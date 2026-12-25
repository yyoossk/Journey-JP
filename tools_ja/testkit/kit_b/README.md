# kit_b（ファイアレッド改良パッチ v1.12.2 の かせき・つり・そだてや・サファリ）の 確かめの 道具

- `f.py`：final_f/f.py が もと。kb＝機能を 入れた 日本語版（JP_ROM、ふつう work/journey_jp.gba）、jb＝入れない 版
  （KB_BASE、work/scratch/kitb_base.gba。kit_b.patch を 0 に して 組んだ もの）、e5＝英語 v1.0.5。ステートは work/scratch/kitb/ss
- `stcopy.sh`：work/scratch/final_c・final_d の ステート（_jp）を work/scratch/kitb/ss の _kb・_jb に 写す（sf3・home2 を 使う）
- `sdis.py`：スクリプトを 1 命令ずつ 出す（script_guard の 命令の表）
- `t_fossil.py`：#42 グレンの けんきゅうじょで かいのカセキを わたす。kb は「ふっかつ させて ほしいかい？」→ すぐ
  「はい どうぞ！」で うけとり（0x406A＝0 に もどる）、jb は「まあまあ！ じかんが かかるんだ」（0x406A＝1）
- `t_fish.py`：#44 サファリ（sf3）で StartFishing(さお) を 看板の callnative で 呼んで、かかるか を 数える。
  せってい「つりゲーム」なし（0x40FC＝1）：jb は ボロ 13/30・いい 9/30・すごい 14/30（Random の 半分）、kb は どれも 30/30。
  「つりゲーム」あり（ふつう）：jb も kb も いつも かかって すぐ つりバー（もとから）
- `t_dc.sh`：#46 そだてやの「いまは レベル◯だ！」（../daycare/r5t.py）
- `t_sf_menu.py`・`t_sf_steps.py`：#40 サファリの STARTメニュー（「サファリゾーン ボール：30」が もう ある）と、
  700 歩 歩いても おわらない（歩数の きまりが ない）ことの 確かめ
