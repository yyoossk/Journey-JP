#!/bin/sh
# 新しい ゲーム（ng5）から わざを 覚える 画面の ステートを つくる（jp・base それぞれの ROM で）
#   evo0/evo1/evoyn：進化（キャタピー → トランセル、かたくなる）
#   pyn0：バッグの ふしぎなアメ で コラッタ Lv7（きあいだめ）の「しかし … せいいっぱいだ」の 前
#   bat0：やせいの ポッポと たたかって たおした あと（コラッタ が レベル 7 に なる 前）
cd "$(dirname "$0")"
./mk_evo.sh
SETUP=cat python3 seq.py ng5 mk_pyn0 'S W40 D W20 D W20 A W90 R W30 R W30 R W30 R W30 A W30 A W60 D W30 A W90 A W60 A W60 A W60 A W60 .' pyn0
SETUP=rat_battle python3 seq.py ng5 mk_bat0 'W200 A W60 A W60 A W60 A W100 A W100 A W100 A W100 A W100 A W100 .' bat0
