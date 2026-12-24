# テスト用の道具（作業用の環境）

日本語版を英語版と並べて動かして確かめるときに使った道具です。
画面写真・ステート（.ss）・セーブ（.sav）・ROM は入れていません（ROM は roms/ に各自で置く）。

- 土台のハーネス：`tools_ja/harness/`（gbah.c をビルドして使う。`build.sh`）
- フォルダは作業ごと（もとは /tmp/<名前>/ に置いていたもの）
  - `final_a` `final_b` `final_c_lib` … 通しの確認（final_c_lib/f.py に英語 v1.0.5 の RAM の番地）
  - `final_d` … 最終チェック D（ニビ〜タマムシ・機能の画面。sweep.py で マップの 人・看板に 全部 話しかける、t_*.py は 機能ごと）と その直しの 確かめ（t_fd_*.py：せっていの 値・てもちの もちもの・カレー。ctx.py／dump.py は 英語の 文を 指す 表の ばしょと となりの 文・日本語版の 文を ならべる）
  - `play104_a_d` `play104_b` `play104_c_lib` … v1.0.4 の歩いての確認（nav2.py に v1.0.4 の RAM の番地）
  - `sv5` … ボックス21箱・バッグ・わざマシンの試験（h/ に until・trap を足した gbah）
  - `fixw` `fixfb_w` … 説明の窓の幅の点検（descscan）
  - `colon` … 字の幅の点検（glyphs.py）、訳しのこしの検索（untr*.py）、multichoice を全部出す（mc.py）
  - `fixb` … 英語の文の残り探し、マップに入りなおす（reent.py）
  - `fxscan` … 名前のかぶり・英語の残り（scan.py）
  - `evocmp` … 進化の表の v1.0.5 との比べ
  - `devo` `bb` `gt` … さかさしんか・カモモンズ・ガチャの試験
  - `sp` … ROM のあき領域の点検
  - そのほか（p104・v104・jw・sumport・bagport・jpb・fixfa・fx）は v1.0.4 への移しかえのときの試験
- 道具の中のパス（/tmp/... や /home/claude/Journey-JP/...）は作業したときのままなので、使うときは書きかえてください。
  - `dexchk` … ずかんの おおきさくらべ・けんさく画面の確かめ
  - `final_f` … 最終チェック F と その直し（f.py は JP_ROM・FF_DIR の 環境変数で ROM と 作業の フォルダを かえられる。sweep.py＝マップの 人・看板に 全部 話す、t_mc.py＝multichoice を 番号の はんいで 出す、t_mcfix.py＝F1・F2 の えらぶ窓、t_bike.py＝ハナダの じてんしゃや、t_elev.py＝タマムシデパートの エレベーター。ステートは /tmp/final_f/ss の home など）
  - `trw` … トロフィーの説明の幅・ステへんこうの矢じるしの確かめ
  - `nover` … 版の表示を消した所の確かめ（title.py＝タイトル画面と メニューを 英語版と ならべる、hof.py＝殿堂入りの 黒い画面、credits.py＝スタッフロールの 終わりまで。ステートは /tmp/play104_c/ss/champ1.jp.ss など）
  - `daycare` … そだてやの レベル・ねだんの確かめ（r5.py＝5ばんどうろの そだてやに あずけた ステートを作る、r5t.py＝歩数・けいけんちを 入れて 話す、rep.py＝2 ひきの そだてや、mon.py＝ポケモンの 読み書き）。直しは tools_ja/orig_fixes.py
  - `kit_e` … キットの #45・#47・#51・#52 の確かめ（f.py は kit_b/f.py を写したもの：ke＝JP_ROM（/tmp/kite.gba）、jb＝KE_BASE（/tmp/kite_base.gba）、ステートは /tmp/kite/ss の mewtwo_ke.ss（/tmp/play104_c/ss/mewtwo.jp.ss の写し））。t45_mb.py・t45_buy.py＝セキエイの マスターボール、t47_mewtwo.py（caught）・t47_mew.py＝伝説の 再出現、t51_mystic.py（NODEX=1）・t51_ferry.py（WHICH=navel／birth、AURORA_GIVE）・t51_legends.py・t51_birth.py＝チケット・へそのいわ・たんじょうのしま、t52_tm.py＝わざマシン 全部。maps.py・findobj.py・sdis.py・scan.py・scan2.py は マップの イベント・スクリプトの 調べ
  - `eng_left` … 英語のまま 残っていた 文の 直し（tools_ja/eng_left.py）の 確かめ（むしよけ・シーギャロップの「そのほか」・ブラックジャック・サバイバルどうじょうの きろく・ふしぎなおくりもの・つりバー など。くわしくは eng_left/README.md）
  - `kit_f` … キットの #48 バトルタワー・#49 マスタートレーナーの確かめ（k.py：KITF_ROM の ROM、ステートは /tmp/kitf/ss → /tmp/final_d/ss → /tmp/play104_c/ss）。t_bt*.py＝バトルタワー、t_ms*.py＝マスタートレーナー、t_dojo*.py＝サバイバル道場。gen_master.py＝kit_f_master.json を 作る（reach_ms.py＝マサラから 歩き・なみのりで たどれる マス）、t_reach.py＝151 人に 話せるか・通り道を ふさがないか（ROM だけで）、t_talk_all.py＝全員に ワープして 話しかける、t_surf_talk.py＝なみのりで 話す、t_reach_shots.py＝おき場所の 写真、t_oak_lv.py＝オーキドの レベル（スケーリング）、t_hp_mega.py・t_hp_boss.py＝あいての HP の 数字（メガシンカ・伝説の オーラ）、t_dojo_full.py＝道場を 最後まで、t_combo.py＝L／R・ニックネーム・むげんスプレーの SELECT、t_newgame.py＝新しい ゲーム（ng・battle・mom）
