#!/bin/sh
# mGBA 0.10.3 をソースからビルドして、テスト用の道具 gbah を作る
# 使い方: sh tools_ja/harness/build.sh [mGBA を置く場所（初期値 ext/mgba。ext/ は JJP_EXT で かえられる）]
#   ふつうは tools_ja/setup.sh が よぶ。前の 置き方（リポジトリの となりの ../mgba）が あれば それを 使う
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
EXT=${JJP_EXT:-$ROOT/ext}
if [ -n "$1" ]; then MGBA=$1
elif [ ! -d "$EXT/mgba" ] && [ -d "$ROOT/../mgba" ]; then MGBA=$ROOT/../mgba
else MGBA=$EXT/mgba; fi
[ -d "$MGBA" ] || git clone -q --depth 1 -b 0.10.3 https://github.com/mgba-emu/mgba "$MGBA"
mkdir -p "$MGBA/build"
cd "$MGBA/build"
[ -f libmgba.a ] || {
  cmake .. -DCMAKE_BUILD_TYPE=Release -DBUILD_QT=OFF -DBUILD_SDL=OFF -DBUILD_SHARED=OFF -DBUILD_STATIC=ON \
    -DUSE_FFMPEG=OFF -DUSE_ZLIB=ON -DUSE_PNG=ON -DUSE_LIBZIP=OFF -DUSE_MINIZIP=OFF -DUSE_SQLITE3=OFF \
    -DUSE_ELF=OFF -DUSE_LUA=OFF -DUSE_EDITLINE=OFF -DM_CORE_GB=OFF -DUSE_EPOXY=OFF -DBUILD_GL=OFF \
    -DBUILD_GLES2=OFF -DBUILD_GLES3=OFF -DENABLE_SCRIPTING=OFF -DUSE_DISCORD_RPC=OFF >/dev/null
  make -j"$(nproc)" mgba >/dev/null
}
cc -O2 -o "$HERE/gbah" "$HERE/gbah.c" -I"$MGBA/include" -I"$MGBA/build/include" -DM_CORE_GBA -DUSE_PNG -DUSE_ZLIB \
  "$MGBA/build/libmgba.a" -lpng -lz -lm -lpthread
echo "できた: $HERE/gbah"
