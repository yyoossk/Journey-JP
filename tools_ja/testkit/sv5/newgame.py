import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
rom=sys.argv[1]; out=sys.argv[2]
import os
if os.path.exists(f'{JJP_SCR}/sv5/ngx.sav'): os.remove(f'{JJP_SCR}/sv5/ngx.sav')
g=GBA(rom,sav=f'{JJP_SCR}/sv5/ngx.sav')
for t in range(60):
    for i in range(5): g.press('A'); g.run(30)
for k in ['R']*6: g.press(k); g.run(40)
for t in range(7):
    for i in range(5): g.press('A'); g.run(30)
g.press('LEFT'); g.run(30)
for i in range(4): g.press('DOWN'); g.run(30)
g.press('A'); g.run(30)
for t in range(150):
    for i in range(5): g.press('A'); g.run(30)
g.shot(out+'.png'); g.save_state(out)
print(hex(g.r32(0x30054DC)), hex(g.r32(0x30054E0)), hex(g.r32(0x3006A18+4)))
