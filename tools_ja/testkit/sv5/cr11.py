import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/w_pre.ss')
hist=[]
for k in range(600000):
    pc=g.pc(); hist.append(pc)
    sp=int(g.cmd('reg',13),16) if k%50==0 else 0x3007000
    if sp<0x3000000: break
    g.bp(0x1,1,f'{JJP_SCR}/sv5/_b.txt')
out=[];last=None
for p in hist:
    if last is None or not (0<=p-last<=4): out.append(p)
    last=p
o2=[x for x in out if x>=0x8000000]; print(' '.join(hex(x) for x in o2[-40:]))
