# 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
export JJP_ROOT="${JJP_ROOT:-$(cd "$(dirname "$0")/../../.." && pwd)}"
export JJP_TK="$JJP_ROOT/tools_ja/testkit" JJP_EXT="${JJP_EXT:-$JJP_ROOT/ext}" JJP_SCR="${JJP_SCR:-$JJP_ROOT/work/scratch}"
export JJP_ROM="${JJP_ROM:-$JJP_ROOT/work/journey_jp.gba}"
cd ${JJP_TK}/play104_b
timeout 900 python3 go.py c_r13b c_r14a 'S' > c_r14.log 2>&1
timeout 2400 python3 explore.py c_r14a c_r14 c_r14b - 1 >> c_r14.log 2>&1
timeout 900 python3 go.py c_r14b c_r15a 'W' >> c_r14.log 2>&1
timeout 2400 python3 explore.py c_r15a c_r15 c_r15b - 1 >> c_r14.log 2>&1
timeout 900 python3 go.py c_r15b c_fu0 'W' >> c_r14.log 2>&1
python3 ${JJP_SCR}/pb/q.py c_r14a c_r15a c_fu0 >> c_r14.log 2>&1
