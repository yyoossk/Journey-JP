# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_TK}/play104_b
timeout 2500 python3 explore.py c_r8t c_r8 c_r8b "54:0" 1 > c_r8.log 2>&1
timeout 900 python3 go.py c_r8b c_lv0 'E' >> c_r8.log 2>&1
timeout 5000 python3 explore.py c_lv0 c_lv c_lv1 "$(python3 -c "print(','.join(['42:%d'%i for i in range(8)]+['35:%d'%i for i in range(80,100)]))")" 8 > c_lv.log 2>&1
