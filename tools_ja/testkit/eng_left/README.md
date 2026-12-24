# eng_left（英語のまま 残っていた 文の 直し）の 確かめの 道具

直しは tools_ja/eng_left.py、点検は `python3 -I tools_ja/reach.py --missing <日本語版.gba>` の 5)・6)。
道具の 中の パス（/tmp/engl/... /tmp/kite/ss/mewtwo_ke.ss /tmp/kitb/ss/sf3_kb.ss /tmp/fdx/ss/bag0_jp.ss）は 作業した ときの まま。

- `scr.py ROM ステート spray|dexnav|code|money` … 文を 出す スクリプトを 動かして 窓を 写す（むしよけ・ポケトレ・チートコード・もらいもの）
- `t_ferry.py` … クチバの ふなのり → シーギャロップの 行き先（「そのほか」）。kit_e の f.py を つかう（JP_ROM・FF_DIR）
- `t_bj.py` … ブラックジャック（special 0x283）の 上の帯
- `t_sp.py 番号 名前` … special を 動かして 写す（0x2B3 ＝ サバイバルどうじょうの きろく）
- `t_mg.py 81BBEC5` … gMain.callback2 を ふしぎなおくりものの 画面に して 見出しを 写す
- `t_fish3.py` … つりバー（kit_b の f.py。サファリの ステート sf3）
- `t_run.py スクリプト 名前` … ROM の スクリプトを call で 動かす（ファンクラブ 0x3C39B0 など）
- `where2.py 種類…` … マップに 置いた タイルの メタタイルの 種類（レイアウトの +0x18：1＝FR の u32・0x1FF、2＝u16・0xFF、1 つめの 絵 640）。
  `gims.py`・`gims2.py` … GetInteractedMetatileScript（0x8153F08）の 種類 → スクリプト と、マップに その 種類が あるか
- `t_rw2.py` … ROM の 読み出しの 見はり（rwatch）で、英語の 文が 読まれるか
