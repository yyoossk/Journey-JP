import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/sv5/p5.sav'); g.load_state(f'{JJP_SCR}/sv5/a2.ss')
st=0x202d968
for o in range(0,0xA9D0,4): g.w32(st+o,0xA5000000|o)
g.press('START'); g.run(60)
g.press('UP'); g.run(20); g.press('UP'); g.run(20); g.shot(f'{JJP_SCR}/sv5/m2.png')
g.press('A'); g.run(90); g.shot(f'{JJP_SCR}/sv5/m3.png')
g.press('A'); g.run(400); g.shot(f'{JJP_SCR}/sv5/m4.png')
g.press('A'); g.run(400); g.shot(f'{JJP_SCR}/sv5/m5.png')
g.close()
