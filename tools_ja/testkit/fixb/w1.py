import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from fb import *
d=Duo('fb_pq2') if False else Duo('fb_gc')
d.walkto((13,13)); d.face('down')
for k in range(3): d.press('a',1,60)
g=d.G[1]
g.watch(0x03000000,0x03008000)
d.press('a',1,60)
g.wlog(f'{JJP_SCR}/fixb/wlog.txt')
g.watch(0,0)
d.G[1].shot(f'{JJP_SCR}/fixb/shots/w1.png')
