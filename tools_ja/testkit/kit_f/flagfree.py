import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, pickle
sys.path.insert(0, f'{JJP_ROOT}/tools_ja')
from fr_align import maps
used = set()
for pk in (f'{JJP_SCR}/kitf/v105.pkl', f'{JJP_SCR}/kitf/jp.pkl'):
    f, v = pickle.load(open(pk, 'rb')); used |= set(f)
for rom in (f'{JJP_ROOT}/roms/journey_v105.gba', f'{JJP_SCR}/kitf/base.gba'):
    d = open(rom, 'rb').read()
    for h in maps(d):
        ev = struct.unpack_from('<I', d, h + 4)[0] - 0x08000000
        no = d[ev]; op = struct.unpack_from('<I', d, ev + 4)[0] - 0x08000000
        for k in range(no):
            used.add(struct.unpack_from('<H', d, op + 24 * k + 20)[0])
print('object flags+scripts', len(used))
free = [f for f in range(0x900) if f not in used and not (0x500 <= f <= 0x7A1)]
runs = []; s = None
for f in range(0x901):
    if f in free and s is None: s = f
    if f not in free and s is not None: runs.append((s, f - 1)); s = None
for a, b in runs:
    if b - a >= 7: print('%X-%X (%d)' % (a, b, b - a + 1))
