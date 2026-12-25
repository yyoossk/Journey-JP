import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/sv5')
from boot import *
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(sys.argv[1]); g.run(2)
g.watch(0x2000060,0x2002470)
for i in range(int(sys.argv[2])): g.press('A'); g.run(40)
g.wlog(f'{JJP_SCR}/sv5/w7.txt'); g.shot(f'{JJP_SCR}/sv5/w7.png')
