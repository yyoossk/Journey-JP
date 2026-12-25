# eng_left（英語のまま 残っていた 文の 直し）の 確かめの 道具

直しは tools_ja/eng_left.py、点検は `python3 -I tools_ja/reach.py --missing <日本語版.gba>` の 5)・6)。
道具の 中の パス（work/scratch/engl/... work/scratch/kite/ss/mewtwo_ke.ss work/scratch/kitb/ss/sf3_kb.ss work/scratch/fdx/ss/bag0_jp.ss）は 作業した ときの まま。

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
- `fish1.py` … サファリの ステートで StartFishing(すごいつりざお)（0x816F4B9）を g.call で 呼び、かかるまで 乱数を かえて、つりバーの 始まりの ステート（work/scratch/engl/fb/_h1.ss。つりの タスクは 1 つ）を 作る
- `fwin.py 4` … つりバーの タスク（gTasks 0x3006F78 の 4 ばん）の data[9]（すすみ、0x780 で つれる）を 1919 に して「〜は ポケモンを つりあげた！」を 出す
- `ftask4.py` … つりバーの とちゅうで B →「この ポケモンを にがしますか？」と はい／いいえ（ステートは _h.ss）
- `msgs2.py` … ファンクラブの 文（0x83C3F09）を 8004＝4（マチス）・6（キョウ）で special 0x255 の あと 出す
  （Journey の スクリプトは 8004 を 8〜0xF に しか しないので、ふつうは 出ない）、「この 〜を すてますか？」（ポロックケース の 文。Journey では 出ない）を はい／いいえ と
- `party.py` … てもちの 画面で DisplayPartyPokemonDescriptionText（0x8256851）を 説明 12「もってない」・11「もってる」で 呼んで 箱に 書く（窓を 0x11 で ぬって から）
