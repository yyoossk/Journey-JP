# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_TK}/play104_b
timeout 1500 python3 explore.py r7a r7 r7b "35:33" 1 > r7.log 2>&1
timeout 900 python3 go.py r7b cl0 'W' >> r7.log 2>&1
timeout 5000 python3 explore.py cl0 cl cl1 "$(python3 -c "print(','.join('44:%d'%i for i in range(20)))")" 3 > cl.log 2>&1
