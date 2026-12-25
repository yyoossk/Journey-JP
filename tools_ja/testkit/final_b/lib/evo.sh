# evo.sh state name
# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
python3 ${JJP_TK}/final_b/lib/ia.py $1 ${JJP_SCR}/final_b/ft/$2.ss $2 "I:102,5 w200 s w60 d a w80 r r r r . a . a . a w60 . a w60 . a w60 . a w60 . a w100 . w200 . w200 . w200 . w200 . a . a . a . a . a . a . b . b . b ."
