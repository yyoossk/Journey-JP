#!/bin/sh
# キットの 機能を 1 つだけ 入れない ROM（くらべる 用の base）を work/scratch/ に 組む（JJP_SCR で かえられる）
#   sh tools_ja/testkit/mkbase.sh [a b c d e f]   （初期値 ぜんぶ。2 本ずつ 同時に 組む）
#   kit_a → kita_base.gba（KITA_BASE）  kit_b → kitb_base.gba（KB_BASE）  kit_c → kitc_base.gba（KC_BASE）
#   kit_d → kitd_base.gba（KD_BASE）    kit_e → kite_base.gba（KE_BASE）  kit_f → kitf/base.gba（KITF_BASE）
# 機能を 入れた ほう（jp・kb・ke など）は ふつうの work/journey_jp.gba（JJP_ROM）を 使う
set -e
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
SCR=${JJP_SCR:-$ROOT/work/scratch}
cd "$ROOT"
mkdir -p "$SCR/kitf" "$SCR/log"
[ $# -gt 0 ] || set -- a b c d e f
for k in "$@"; do
  out=$SCR/kit${k}_base.gba
  [ "$k" = f ] && out=$SCR/kitf/base.gba
  echo "JP_SKIP=kit_$k JP_OUT=$out python3 -I tools_ja/build.py > $SCR/log/base_kit_$k.log 2>&1 && echo 'できた: $out' || echo 'しっぱい: kit_$k（$SCR/log/base_kit_$k.log）'"
done | xargs -P 2 -I{} sh -c '{}'
