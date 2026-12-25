#!/bin/sh
# maps.txt の マップを 2 本ずつ sweep_g.py で 回す（ログ work/scratch/final_g/log/）
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
export JP_ROM=${JP_ROM:-${JJP_ROM}} FE_SS=${FE_SS:-${JJP_SCR}/final_g/ss} FE_SH=${FE_SH:-${JJP_SCR}/final_g/shots} FE_SAV=${FE_SAV:-${JJP_SCR}/final_g/sav}
cd "$(dirname "$0")"
grep -v '^#' ${1:-maps.txt} | xargs -P ${P:-2} -L 1 sh -c 'timeout 1500 python3 -W ignore sweep_g.py "$0" "$1" "$2" > ${JJP_SCR}/final_g/log/run_$0.txt 2>&1; echo "end $0 $?"'
