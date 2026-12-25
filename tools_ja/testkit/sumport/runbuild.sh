#!/bin/sh
# 失敗した step を JP_SKIP に足しながら build.py を動かす（自分のモジュールは とばさない）
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_ROOT}
SKIP="$1"
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  JP_SKIP="$SKIP" JP_TRACE=1 timeout 900 python3 -I tools_ja/build.py > ${JJP_SCR}/jw/build.log 2>&1
  rc=$?
  if [ $rc -eq 0 ]; then echo "OK skip=$SKIP"; exit 0; fi
  last=$(grep '^\[step\]' ${JJP_SCR}/jw/build.log | tail -1 | sed 's/\[step\] //')
  echo "fail at $last: $(tail -1 ${JJP_SCR}/jw/build.log)"
  case "$last" in
    naming_labels|naming_kb|party_ability_gfx|summary_labels|summary_fixes|summary_fixes2|summary_fixes3|form_fixes) echo "MINE FAILED"; exit 1;;
  esac
  SKIP="$SKIP,$last"
done
