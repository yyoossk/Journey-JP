import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1])
g.load_state(f'{JJP_SCR}/fxscan/menu.ss')
ids=[int(x) for x in sys.argv[2].split(',')]
for k,i in enumerate(ids):
    g.w16(0x20144c8+4*k,i); g.w16(0x20144ca+4*k,0xAC65)
print(g.read(0x20144c8,24).hex())
for k in range(4): g.press('UP'); g.run(10)
g.press('A'); g.run(120)
print(g.read(0x20144c8,24).hex())
for k in range(8): g.press('RIGHT'); g.run(30)
g.shot('sh/t.png')
g.close()
