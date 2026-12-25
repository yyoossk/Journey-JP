#!/bin/sh
# 作業用の環境を ととのえる（tools_ja/testkit/README.md の「作業用の環境の使い方」）
#   sh tools_ja/setup.sh          … 組み立て・パッチ・テスト・ブログに いるものを ぜんぶ
#   sh tools_ja/setup.sh --all    … そのうえ キットを しらべた ときの ソース（exp115・FRLG-Plus・FireRed-Gunk-JP・Journey の 説明）も
#   sh tools_ja/setup.sh --check  … ROM と 道具が そろっているか 見るだけ
# 置き場所（どれも git に 入れない）
#   ext/           よその ソースと 道具（tools_ja/third_party.txt の コミット）。JJP_EXT で かえられる
#   work/          組み立てた ROM・パッチ・あいだの ファイル
#   work/scratch/  テストの ステート・画面・ログ（もとは /tmp/<名前>/ に 置いていたもの）。JJP_SCR で かえられる
# 前の 置き方（リポジトリの となりに ../exp117 ../HeartSoul-JP ../mgba ../flips ../RomPatcher.js）が あれば
# 取りなおさずに ext/ から つなぐ（シンボリックリンク）。
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
EXT=${JJP_EXT:-$ROOT/ext}
SCR=${JJP_SCR:-$ROOT/work/scratch}
ALL=0; CHECK=0
for a in "$@"; do
  case $a in
    --all) ALL=1 ;;
    --check) CHECK=1 ;;
    *) echo "知らない 引数: $a"; exit 1 ;;
  esac
done
cd "$ROOT"
say() { printf '\n== %s\n' "$*"; }

# ---------------------------------------------------------------- 1. いる 道具
say "1. いる 道具（入っていなければ 入れる 方法を 出す）"
miss=0
for c in python3 git gcc make cmake clang ld.lld llvm-objdump xz tar; do
  if command -v $c >/dev/null 2>&1; then echo "  ある  $c"; else echo "  ない  $c"; miss=1; fi
done
command -v node >/dev/null 2>&1 && echo "  ある  node（RomPatcher.js での 確かめに 使う）" || echo "  ない  node（なくても よい。RomPatcher.js での 確かめを とばす）"
python3 -c 'import PIL, numpy' 2>/dev/null && echo "  ある  Pillow・numpy" || { echo "  ない  Pillow・numpy（python3 -m pip install pillow numpy）"; miss=1; }
pkg-config --exists libpng zlib 2>/dev/null && echo "  ある  libpng・zlib（開発用）" || { echo "  ない  libpng・zlib の 開発用（apt install libpng-dev zlib1g-dev）"; miss=1; }
fc=$(ls /usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc "${JJP_FONT_DIR:-/nonexistent}/NotoSansCJK-Black.ttc" 2>/dev/null | head -1)
[ -n "$fc" ] && echo "  ある  Noto Sans CJK の 字（ブログの 見出しの 画像）" || echo "  ない  Noto Sans CJK Black/Bold/Regular（ブログだけに 使う。apt install fonts-noto-cjk fonts-noto-cjk-extra、または JJP_FONT_DIR）"
if [ $miss = 1 ]; then
  echo
  echo "  Ubuntu・Debian なら："
  echo "    sudo apt install python3 python3-pip git build-essential cmake clang lld llvm libpng-dev zlib1g-dev pkg-config xz-utils fonts-noto-cjk fonts-noto-cjk-extra nodejs"
  echo "    python3 -m pip install pillow numpy"
  [ $CHECK = 1 ] || exit 1
fi

# ---------------------------------------------------------------- 2. ROM
say "2. ROM（roms/ に 自分で 置く。git には 入れない）"
python3 -I tools_ja/check_roms.py || { echo "  ROM が そろっていない（tools_ja/testkit/README.md の 表）"; [ $CHECK = 1 ] || exit 1; }
[ $CHECK = 1 ] && exit 0

# ---------------------------------------------------------------- 3. よその ソース
say "3. よその ソースを ext/ に（tools_ja/third_party.txt の コミット）"
mkdir -p "$EXT"
grep -v '^#' tools_ja/third_party.txt | while read -r name url commit rest; do
  [ -n "$name" ] || continue
  case $name in exp115|FRLG-Plus|FireRed-Gunk-JP|pokemon-journey-docs) [ $ALL = 1 ] || continue ;; esac
  dst=$EXT/$name
  if [ -e "$dst" ]; then echo "  ある  $name"; continue; fi
  if [ -d "$ROOT/../$name/.git" ] && [ "$(git -C "$ROOT/../$name" rev-parse HEAD 2>/dev/null)" = "$commit" ]; then
    ln -s "$ROOT/../$name" "$dst"; echo "  つないだ  $name → ../$name"; continue
  fi
  echo "  取ってくる  $name（$url $commit）"
  git init -q "$dst"
  git -C "$dst" remote add origin "$url"
  GIT_LFS_SKIP_SMUDGE=1 git -C "$dst" fetch -q --depth 1 origin "$commit"
  git -C "$dst" -c advice.detachedHead=false checkout -q FETCH_HEAD
  git -C "$dst" branch -q master 2>/dev/null || true   # Flips の Makefile が master を 数える
done

# ---------------------------------------------------------------- 4. 道具を 組む
say "4. 道具を 組む"
sh tools_ja/harness/build.sh "$EXT/mgba"
if [ ! -x "$EXT/flips/flips" ]; then
  (cd "$EXT/flips" && make TARGET=cli >/dev/null) && echo "  できた: $EXT/flips/flips"
else echo "  ある  flips"; fi
mkdir -p work
gcc -O2 -Wall -o work/bps_encode tools_ja/bps_encode.c && echo "  できた: work/bps_encode"
# RomPatcher.js は 組まなくて よい（make_patch.py が node で rom-patcher-js/RomPatcher.js を よむ）

# ---------------------------------------------------------------- 5. あいだの ファイル
say "5. 組み立てに いる あいだの ファイル（work/）"
python3 -I tools_ja/names_dict.py "$EXT/exp117" "$EXT/HeartSoul-JP"
# work/gfx_v104/ の 絵は build.py が はじめて 使うときに ハーネスで 展開して 作る（tools_ja/gfx_cache.py）

# ---------------------------------------------------------------- 6. テストの ステート
say "6. テストの ステートを $SCR に（tools_ja/testkit/states/）"
sh tools_ja/testkit/states/restore.sh

echo
echo "できた。つぎは："
echo "  python3 -I tools_ja/build.py        → work/journey_jp.gba"
echo "  python3 -I tools_ja/make_patch.py   → work/journey_jp_rev0.bps・work/journey_jp_rev1.bps"
