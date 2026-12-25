#!/bin/sh
# kit_a だけを入れた ROM（work/scratch/kita.gba）と 入れない ROM（work/scratch/kita_base.gba）を 同時に つくる
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_ROOT}
O="kit_b,kit_c,kit_d,kit_e,kit_f"
(JP_SKIP=kit_a,$O JP_OUT=${JJP_SCR}/kita_base.gba python3 tools_ja/build.py > ${JJP_SCR}/kita/base.log 2>&1; echo base $?) &
(JP_SKIP=$O JP_OUT=${JJP_SCR}/kita.gba python3 tools_ja/build.py > ${JJP_SCR}/kita/build.log 2>&1; echo feat $?)
wait
grep "kit_a\|できた\|Error\|Traceback" ${JJP_SCR}/kita/build.log ${JJP_SCR}/kita/base.log
