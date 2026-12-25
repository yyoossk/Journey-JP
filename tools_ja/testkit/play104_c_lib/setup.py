import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from nav2 import *
D=Dual(state=f'{JJP_SCR}/play104_c/ss/boot_t',tag='setup')
for _ in range(5): D.press('b'); D.run(30)
for f in range(0x820,0x828): setflag(D,f)
D.save(f'{JJP_SCR}/play104_c/ss/home')
tele(D,37,7,0,0)
for k,n in (('down',16),('down',16),('down',16),('left',16),('left',16),('down',40)): step(D,k,n)
D.run(300)
print(D.loc(), pos(D.G[0]), layout(D.G[0])[:2])
D.shot('setup')
D.save(f'{JJP_SCR}/play104_c/ss/fuchsia')
