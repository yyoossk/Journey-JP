#!/bin/sh
# 5ばんどうろの そだてやの「いまは レベル◯だ！」（kit_b #46）の 確かめ。../daycare/r5t.py を 使う
#   ステート work/scratch/fixb/st/dcfix_r5dep.jp.ss（../daycare/r5.py で 作る：ミュウ Lv50 を あずけた、レベルせいげん 15）
#   画面は work/scratch/dcfix/<印>_all.png。ROM は 1 つめの 引数（ふつう work/journey_jp.gba）
#   けっか（2026-12-24）：Lv50＋20000歩 →「いまは レベル50だ！」100円・Lv50、Lv10（けいけんち 560）＋20000歩 → 5 あがった・
#   「いまは レベル15だ！」600円・Lv15、Lv10＋300歩 → 1・Lv11、Lv10＋0歩 →「もう きたのか？」「いまは レベル10だ！」・Lv10
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
ROM=${1:-${JJP_ROM}}
D=$(dirname "$0")/../daycare
ST=${JJP_SCR}/fixb/st/dcfix_r5dep.jp.ss
mkdir -p ${JJP_SCR}/dcfix
python3 $D/r5t.py $ROM $ST kb_a 20000 - AAAAAAAAAA &
python3 $D/r5t.py $ROM $ST kb_b 20000 560 AAAAAAAAAA &
python3 $D/r5t.py $ROM $ST kb_c 300 560 AAAAAAAAAA &
python3 $D/r5t.py $ROM $ST kb_d 0 560 AAAAAAAAAA &
wait
