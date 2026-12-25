import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_ROOT}/roms/journey_v105.gba',sav=f'{JJP_SCR}/sv5/ng5.sav'); g.load_state(sys.argv[1])
for t in range(int(sys.argv[3])):
    for i in range(5): g.press('A'); g.run(30)
    if t%40==39: g.shot(f'{JJP_SCR}/sv5/nf%d.png'%t)
g.save_state(sys.argv[2]); g.shot(f'{JJP_SCR}/sv5/nfend.png')
print(hex(g.r32(0x3006A18+4)))
