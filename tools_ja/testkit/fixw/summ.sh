#!/bin/sh
# summ.sh ROM NAME : 能力の画面（とくせい・わざの説明）
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
python3 ${JJP_TK}/fixw/dd.py ${JJP_SCR}/play104_a/st/d_r25f $2 "W30 S W40 PU W10 PU W10 PU W10 PU W10 PU W10 A W60 A W30 A W150 PR W60 . PR W60 A W60 ." $1
