import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/x.sav'); g.load_state(sys.argv[1]); g.run(1)
for p in range(3): print(p, g.call(S['GetBoxMonDataAt'],0,p,0x12), g.call(S['GetBoxMonDataAt'],0,p,5))
ptr=int(g.call(S['GetBoxedMonPtr'],0,0).split()[0],16); print(hex(ptr), g.read(ptr,80,tmp=f'{JJP_SCR}/sv5/_q.bin').hex())
m=0x203EEC0; print(g.read(m,0x20,tmp=f'{JJP_SCR}/sv5/_q.bin').hex())
