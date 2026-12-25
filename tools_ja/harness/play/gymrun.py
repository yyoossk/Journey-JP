"""ジムへ移動して、いちばん奥の人（リーダー）の前まで歩く
python3 gymrun.py group num warpId out.ss"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, subprocess
P = f'{JJP_ROOT}/tools_ja/harness/play/'
g_, n_, w_, out = sys.argv[1:5]
subprocess.run(['python3', P + 'warpto.py', f'{JJP_SCR}/s/home7S.ss', out + '.w.ss', g_, n_, w_, 'D16 D16 D16 L16 L16 D40'], check=True)
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g = GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(out + '.w.ss')
rom = open(f'{JJP_ROOT}/work/journey_jp.gba', 'rb').read()
ev = struct.unpack('<I', g.read(0x2000074, 4))[0] - 0x8000000
op = struct.unpack_from('<I', rom, ev + 4)[0] - 0x8000000
objs = []
for k in range(rom[ev]):
    x, y = struct.unpack_from('<hh', rom, op + 24 * k + 4)
    if struct.unpack_from('<I', rom, op + 24 * k + 16)[0]:
        objs.append(((x + 7, y + 7), k))
print(objs)
(x, y), _ = min(objs, key=lambda t: t[0][1])
r = subprocess.run(['python3', P + 'nav.py', out + '.w.ss', out, '%d,%d' % (x, y + 1), 'noclip'], capture_output=True, text=True)
print(r.stdout.strip())
