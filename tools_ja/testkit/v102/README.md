# v1.0.2 の 確かめ（たたかいの なかの「OUT OF MEMORY」・BOX18 の 重なり）

ステートは `work/scratch/v102/ss`、画面は `work/scratch/v102/shots`。final_d の ステート（map_d81・home）から 作る。
くらべる 前の 版（v1.0.1 など）は `V102_OLD=ROM` で old として いっしょに 動かせる。

| 道具 | なにを みるか |
|---|---|
| `python3 mkstates.py [jp e4 old]` | たたかいの ステート：act（イワヤマトンネル 1F の トレーナー）・wcave（洞窟の 野生）・wcave2（ダブル）・wout（外の 野生） |
| `python3 t_oom.py [ステート …]` | てもち・バッグを ひらいて もどる 5 とおり（いれかえ・そのまま・つよさを みる・バッグ・20 回）。CRASH／OK と ヒープの のこり |
| `python3 t_faint.py jp act` | ひんしに なって いれかえる |
| `python3 t_null.py` | たたかいを さいごまで（通信の 入れ物 NULL への 書きこみ なし・ヒープが もとに もどる） |
| `python3 t_box18.py jp` | たたかいで BOX18（ボックス19 の 27〜30 ばんめ）が かわらないか |
| `python3 t_repair.py` | v1.0.1 までに BOX18 に 書かれた 絵の データを 読みこみで 消すか |

v1.0.2（jp）の 結果：どれも OK。たたかいの なかの ヒープの のこり（slack）は jp 0x18AB、英語版 v1.0.4（e4）0x788、v1.0.1 は CRASH。
