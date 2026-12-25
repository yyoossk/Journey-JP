import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(5)
g.watch(0x200352C,0x2003530)
print(g.call(0x8114779))
g.run(200); g.shot(f'{JJP_SCR}/sv5/cr0.png')
g.wlog(f'{JJP_SCR}/sv5/w6.txt')
print(hex(g.r32(0x200352C)))
g.save_state(f'{JJP_SCR}/sv5/craft.ss')
