"""テスト用：好きなマップの好きな場所へ移動する（家の出口を「ダイナミックワープ」にして、その行き先を書きかえる）
python3 teleport.py out.ss group num x y   （x y は nav と同じ、マップの左上に 7 を足した座標）
出発は work/scratch/s/home7S.ss（家の中、さいきょうチーム）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
import os; ROM = os.environ.get('ROM',f'{JJP_SCR}/colon/base.gba')
out = sys.argv[1]
grp, num, x, y = map(int, sys.argv[2:6])
g = GBA(ROM); g.load_state(sys.argv[6] if len(sys.argv) > 6 else f'{JJP_SCR}/s/home7S.ss')
d = open(ROM, 'rb').read()
ev = struct.unpack('<I', g.read(0x2000074, 4))[0] - 0x8000000
cnt = d[ev:ev + 4]; ptrs = struct.unpack_from('<IIII', d, ev + 4)
nw = cnt[1]; wp = ptrs[1] - 0x8000000
warps = bytearray(d[wp:wp + 8 * nw])
for i in range(nw):
    warps[8 * i + 6] = 0x7F          # MAP_DYNAMIC（mapNum・mapGroup を 0x7F に）
    warps[8 * i + 7] = 0x7F
FREE = 0x0203FC00
for i, b in enumerate(warps): g.w8(FREE + 0x20 + i, b)
newev = bytes(cnt) + struct.pack('<IIII', ptrs[0], FREE + 0x20, ptrs[2], ptrs[3])
for i, b in enumerate(newev): g.w8(FREE + i, b)
g.w32(0x2000074, FREE)
sb = struct.unpack('<I', g.read(0x3002780, 4))[0]
dyn = struct.pack('<bbbbhh', grp, num, -1, 0, x - 7, y - 7)
for i, b in enumerate(dyn): g.w8(sb + 0x14 + i, b)
for k, n in (('down', 16), ('down', 16), ('down', 16), ('left', 16), ('left', 16), ('down', 40)):
    g.hold(k); g.run(n); g.hold('none'); g.run(10)
g.run(200)
g.save_state(out)
od = g.read(0x2003278, 0x24)
print('now', struct.unpack_from('<hh', od, 0x10), 'map', g.read(sb + 4, 2).hex(), 'sb', hex(sb))
g.shot(f'{JJP_SCR}/colon/s/tele.png')
