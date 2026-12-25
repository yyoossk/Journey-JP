import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/sv5/w.sav')
g.watch(0x2000060,0x2002470)
g.run(400)
for i in range(14): g.press('A'); g.run(60)
g.run(300)
for i in range(10): g.press('B'); g.run(40)
g.press('START'); g.run(60); g.press('UP'); g.run(20); g.press('A'); g.run(200)   # ずかん?
g.shot(f'{JJP_SCR}/sv5/w8.png')
g.wlog(f'{JJP_SCR}/sv5/w8.txt')
