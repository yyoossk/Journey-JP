# スクリプトで 使われている フラグ・変数を 集める（Walker で たどれた 命令）
import sys, struct, collections, pickle
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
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
