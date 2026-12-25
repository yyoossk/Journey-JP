#!/bin/sh
# ステートごとに 新しい ROM（あきを見張る）と くらべる ROM を動かす（2 本ずつ並列）
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cat ${JJP_SCR}/sp/states2.txt | xargs -P 2 -I{} sh -c 'timeout 400 python3 ${JJP_TK}/sp/rtest2.py ${JJP_SCR}/sp/new4.gba ${JJP_SCR}/sp/free4.txt {} new; timeout 400 python3 ${JJP_TK}/sp/rtest2.py ${JJP_SCR}/sp/ref4.gba - {} ref' > ${JJP_SCR}/sp/rt/all.out 2>&1
echo DONE >> ${JJP_SCR}/sp/rt/all.out
