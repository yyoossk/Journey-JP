#!/bin/sh
# 新しい ゲーム（ng5：マサラタウン、主人公の いえの まえ）から 進化の 画面の「わすれさせますか？」までの ステートを つくる
#   evo1：キャタピー Lv6（わざ 4 つ）に ふしぎなアメ → 進化の 画面、evoyn：はい／いいえ が 出た ところ
cd "$(dirname "$0")"
SETUP=cat python3 seq.py ng5 mk_evo0 'S W40 D W20 D W20 A W90 R W30 R W30 R W30 R W30 A W30 A W60 A W90 W60 A W60 A W60 A W60 W100 .' evo0
python3 seq.py evo0 mk_evo1 'W200 W200 W200 W200 A W100 A W100 A W100 A W100 W300 A W100 A W100 .' evo1
python3 evo_yn.py evo1 evoyn
