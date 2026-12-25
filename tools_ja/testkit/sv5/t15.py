import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
from lib4 import *
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(f'{JJP_SCR}/sv5/j1.ss'); g.run(5)
sb1=g.r32(SB1P); g.w32(sb1+0x1A90,0x58455449)
for i in range(180): setslot(g,'items',i,1+i,1+i%99)
g.watch(0x2000000,0x2040000)
g.press('START'); g.run(60)
g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
g.press('A'); g.run(120)
g.wlog(f'{JJP_SCR}/sv5/w2.txt')
g.close()
