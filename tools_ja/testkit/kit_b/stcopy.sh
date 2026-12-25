#!/bin/sh
# work/scratch/final_c/ss・work/scratch/final_d/ss の ステート（_jp・_e5）を work/scratch/kitb/ss の _kb・_jb・_e5 に 写す
#   sh stcopy.sh 名前 [名前…]
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
mkdir -p ${JJP_SCR}/kitb/ss ${JJP_SCR}/kitb/shots ${JJP_SCR}/kitb/sav
for n in "$@"; do
  for d in ${JJP_SCR}/final_d/ss ${JJP_SCR}/final_c/ss ${JJP_SCR}/final_f/ss; do
    if [ -f $d/${n}_jp.ss ]; then
      cp $d/${n}_jp.ss ${JJP_SCR}/kitb/ss/${n}_kb.ss; cp $d/${n}_jp.ss ${JJP_SCR}/kitb/ss/${n}_jb.ss
      [ -f $d/${n}_e5.ss ] && cp $d/${n}_e5.ss ${JJP_SCR}/kitb/ss/${n}_e5.ss
      echo "$n <- $d"; break
    fi
  done
done
