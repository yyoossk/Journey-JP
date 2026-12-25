#!/bin/sh
# テストの ステート（.ss）・セーブ（.sav）を work/scratch/ に ひろげる（JJP_SCR で かえられる）
#   sh tools_ja/testkit/states/restore.sh [名前 …]   （名前を わたすと その 箱だけ。例: final_d__ss kita__ss）
# 箱（<フォルダ の / を __ に>.tar.xz）の 中は もとの /tmp/<フォルダ>/<名前> の 形。もう ある ファイルは 上書きしない
# （テストで 作りなおした ステートを 消さないように）。どの テストが どれを 使うかは tools_ja/testkit/README.md
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../../.." && pwd)
SCR=${JJP_SCR:-$ROOT/work/scratch}
mkdir -p "$SCR"
if [ $# -gt 0 ]; then set -- $(for n in "$@"; do echo "$HERE/$n.tar.xz"; done); else set -- "$HERE"/*.tar.xz; fi
n=0
for f in "$@"; do
  xz -dc "$f" | tar -xf - -C "$SCR" --skip-old-files
  n=$((n + 1))
done
# テストが 書きこむ フォルダ（画面・セーブ・ログ）を 先に 作る
grep -v '^#' "$HERE/dirs.txt" | while read -r d; do [ -n "$d" ] && mkdir -p "$SCR/$d"; done
echo "  ステートの 箱 $n こを $SCR に ひろげた"
