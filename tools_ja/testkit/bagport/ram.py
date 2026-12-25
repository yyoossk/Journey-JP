import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g = GBA(f'{JJP_ROOT}/roms/journey_v104.gba'); g.load_state(f'{JJP_SCR}/v104/lor.ss'); g.run(5)
ew = g.read(0x2000000, 0x40000, tmp=f'{JJP_SCR}/bagport/_d1.bin'); iw = g.read(0x3000000, 0x8000, tmp=f'{JJP_SCR}/bagport/_d2.bin')
open(f'{JJP_SCR}/bagport/ew.bin','wb').write(ew); open(f'{JJP_SCR}/bagport/iw.bin','wb').write(iw)
g.close()
for i in range(0, len(ew)-8, 4):
    a, b = struct.unpack_from('<HH', ew, i)
    if a == 28:
        c, d = struct.unpack_from('<HH', ew, i+4)
        print(hex(0x2000000+i), a, hex(b), c, hex(d), ew[i-8:i+16].hex())
