import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_SCR}/sv5/my.gba',sav=f'{JJP_SCR}/sv5/bag.sav'); g.load_state(f'{JJP_SCR}/sv5/bagtest.ss'); g.run(5)
for k in range(int(sys.argv[1])): g.press('LEFT'); g.run(60)
g.shot(f'{JJP_SCR}/sv5/c0.png')
for n,tag in ((60,1),(60,2),(60,3),(40,4),(1,5)):
    for i in range(n): g.press('DOWN')
    g.run(30); g.shot(f'{JJP_TK}/sv5/c%d.png'%tag)
g.save_state(f'{JJP_SCR}/sv5/bagtest2.ss')
