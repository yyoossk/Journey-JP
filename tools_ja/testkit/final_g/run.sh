#!/bin/sh
# maps.txt の マップを 2 本ずつ sweep_g.py で 回す（ログ /tmp/final_g/log/）
export JP_ROM=${JP_ROM:-/tmp/jpfinal3.gba} FE_SS=${FE_SS:-/tmp/final_g/ss} FE_SH=${FE_SH:-/tmp/final_g/shots} FE_SAV=${FE_SAV:-/tmp/final_g/sav}
cd "$(dirname "$0")"
grep -v '^#' ${1:-maps.txt} | xargs -P ${P:-2} -L 1 sh -c 'timeout 1500 python3 -W ignore sweep_g.py "$0" "$1" "$2" > /tmp/final_g/log/run_$0.txt 2>&1; echo "end $0 $?"'
