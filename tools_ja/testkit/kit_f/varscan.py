# スクリプトで 使われている フラグ・変数を 集める（Walker で たどれた 命令）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, collections, pickle
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
import script_guard as SG
d = open(sys.argv[1], 'rb').read()
w = SG.walker(d)
flags = collections.Counter(); vars_ = collections.Counter()
FL = {0x29, 0x2A, 0x2B}
VARARGS = {0x16: 'v.', 0x17: 'v.', 0x18: 'v.', 0x19: 'vv', 0x1A: 'vv', 0x21: 'v.', 0x22: 'vv', 0x26: 'v', 0x8F: '', }
for a, n in w.ins.items():
    op = d[a]
    if op in FL:
        flags[struct.unpack_from('<H', d, a + 1)[0]] += 1
    elif op in VARARGS:
        spec = VARARGS[op]
        for i, c in enumerate(spec):
            if c == 'v':
                o = a + 1 + 2 * i if op != 0x26 else a + 1
                vars_[struct.unpack_from('<H', d, o)[0]] += 1
    elif op == 0x5C:
        pass
pickle.dump((flags, vars_), open(sys.argv[2], 'wb'))
print('flags', len(flags), 'vars', len(vars_), 'ins', len(w.ins))
