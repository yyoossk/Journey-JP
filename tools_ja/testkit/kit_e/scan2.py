import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle, struct, sys
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
import enums
sp = enums.load(f'{JJP_EXT}/exp115/include/constants/species.h', 'SPECIES_')
d = open(f'{JJP_ROOT}/roms/journey_v104.gba', 'rb').read()
s = pickle.load(open(f'{JJP_SCR}/kite_scan.pkl', 'rb'))
ins = sorted(s['ins'])
import bisect
for a in ins:
    op = d[a]
    if op == 0x25 and struct.unpack_from('<H', d, a + 1)[0] == 0x1E1:
        # 前の setvar 0x8004
        k = bisect.bisect_left(ins, a)
        for b in reversed(ins[max(0, k - 12):k]):
            if d[b] == 0x16 and struct.unpack_from('<H', d, b + 1)[0] == 0x8004:
                v = struct.unpack_from('<H', d, b + 3)[0]
                print('special1E1', hex(a), v, sp.get(v)); break
    if op == 0x23 and struct.unpack_from('<I', d, a + 1)[0] == 0x0A22A55D:
        print('createmon', hex(a), d[a+5:a+12].hex(), sp.get(struct.unpack_from('<H', d, a + 7)[0]))
