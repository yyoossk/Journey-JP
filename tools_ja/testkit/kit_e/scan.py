# 英語 v1.0.4 の スクリプトを 全部 たどって、setwildbattle（ポケモン・レベル）・フラグ・変数の 使い方を 集める
import sys, struct, collections, pickle, os
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
import script_guard as sg
ROM = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/Journey-JP/roms/journey_v104.gba'
d = open(ROM, 'rb').read()
w = sg.walker(d)
flags = collections.defaultdict(list)   # flag -> [(op, at)]
vars_ = collections.defaultdict(list)
wild = []
for a in sorted(w.ins):
    op = d[a]
    if op in (0x29, 0x2A, 0x2B):
        flags[struct.unpack_from('<H', d, a + 1)[0]].append((op, a))
    elif op in (0x16, 0x17, 0x18, 0x19, 0x21, 0x22, 0x1A):
        v = struct.unpack_from('<H', d, a + 1)[0]
        vars_[v].append((op, a))
        if op in (0x19, 0x22, 0x1A):
            v2 = struct.unpack_from('<H', d, a + 3)[0]
            vars_[v2].append((op, a))
    elif op == 0xB6:
        wild.append((a, struct.unpack_from('<H', d, a + 1)[0], d[a + 3]))
pickle.dump(dict(flags=dict(flags), vars=dict(vars_), wild=wild, ins=set(w.ins)), open('/tmp/kite_scan.pkl', 'wb'))
print('命令', len(w.ins), 'wild', len(wild))
