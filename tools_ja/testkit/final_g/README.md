# final_g（最終チェック G：カントー・ナナシマ 61 マップの 人・看板 ぜんぶ）

- f.py：final_e の f.py と 同じ（環境変数 JP_ROM・FE_SS・FE_SH・FE_SAV）
- sweep_g.py：マップに ワープし、人・看板に ひとりずつ 話しかける（うろうろする 人は 4 回まで 位置を 見なおす）。A を おすたびに gStringVar4（0x0203B96C）を 読んで ログ（$FE_SH/../log/<名前>_jp.jsonl）に 文・英字の 列・ふめいの 字を 書く。会話の あとで 動けるか（もどれたか）も 見る
  - 注意：ゲームを 動かしている とちゅうで GetStringWidth を call で よぶと、そのあとの 戦闘の はじめで ゲームが リセットする（タイトルに もどる）。幅は widths.py で あとから はかる
- widths.py：ログの 文を 行ごとに GetStringWidth（0x8275224・字体 2）で はかって ログに 書きこむ
- scan.py：ログの 点検（英字・ふめいの 字・幅・1 ページ 3 行・もどれない・文が 出ない）
- ui.py：会話の 窓 いがいの 窓（メニュー・ショップ・はい／いいえ）が 出た 画面だけの シート
- run.sh・maps.txt：マップの 一覧を 2 本ずつ 回す。ステートは final_e の home2（work/scratch/final_g/ss/home2_jp.ss）
