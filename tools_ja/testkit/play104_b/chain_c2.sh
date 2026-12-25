# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_TK}/play104_b
while pgrep -f "explore.py c_lv0r" > /dev/null; do sleep 10; done
timeout 900 python3 go.py c_lv1 c_r12a 'S' > c_r12.log 2>&1
timeout 2400 python3 explore.py c_r12a c_r12 c_r12b - 1 >> c_r12.log 2>&1
timeout 900 python3 go.py c_r12b c_r13a 'S' >> c_r12.log 2>&1
python3 ${JJP_SCR}/pb/q.py c_r12b c_r13a >> c_r12.log 2>&1
