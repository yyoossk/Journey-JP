import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys,random
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open(f'{JJP_SCR}/sv5/syms.txt')}
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(2)
BUF=0x0203F800
g.call(S['SetBoxMonAt'], 0, 0, 0x2036130)
for kv in sys.argv[1:]:
    req,val=map(int,kv.split(':'))
    if req==16:
        random.seed(1)
        for i,c in enumerate([random.randint(0x01,0x50) for _ in range(10)]): g.w8(BUF+i,c)
    else: g.w32(BUF,val)
    g.call(S['SetBoxMonDataAt'], 0, 0, req, BUF)
g.call(0x82617c1, 2); g.run(200); g.shot(f'{JJP_SCR}/sv5/tbx.png'); print(sys.argv[1:],'OK' if g.r32(0x3006A1C)==0x8261c31 else 'BAD '+hex(g.r32(0x3006A1C)))
