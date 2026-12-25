# 英語 v1.0.4 の スクリプトを 全部 たどって、setwildbattle（ポケモン・レベル）・フラグ・変数の 使い方を 集める
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, collections, pickle, os
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
import script_guard as sg
ROM = sys.argv[1] if len(sys.argv) > 1 else f'{JJP_ROOT}/roms/journey_v104.gba'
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
pickle.dump(dict(flags=dict(flags), vars=dict(vars_), wild=wild, ins=set(w.ins)), open(f'{JJP_SCR}/kite_scan.pkl', 'wb'))
print('命令', len(w.ins), 'wild', len(wild))
