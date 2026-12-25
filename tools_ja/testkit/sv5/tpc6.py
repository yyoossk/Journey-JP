import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys,shutil
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
shutil.copy(f'{JJP_SCR}/sv5/ngx.sav',f'{JJP_SCR}/sv5/t6.sav')
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/t6.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(2)
b=int(sys.argv[1])
if b>=0: g.call(S['SetBoxMonAt'], b, 0, 0x2036130)
print(g.call(0x8220F0D,0)); g.run(30); g.close()
g=boot(f'{JJP_SCR}/sv5/full.gba',f'{JJP_SCR}/sv5/t6.sav','z')
for i in range(15): g.press('B'); g.run(40)
g.call(0x82617c1, 2); g.run(200); g.shot(f'{JJP_SCR}/sv5/t6.png'); print(hex(g.pc()))
