import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g2=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g2.load_state(f'{JJP_SCR}/sv5/pre5.ss')
g2.bp(0x1, 40000, f'{JJP_SCR}/sv5/_b.txt')
hist=[]
for k in range(9661):
    pc=g2.pc(); hist.append(pc)
    if pc in (0x8000000,0x8000004) or (pc < 0x8000300 and pc>=0x8000000):
        print('k',k,'pc',hex(pc)); print('prev', [hex(x) for x in hist[-12:]]); 
        print([hex(int(g2.cmd('reg',i),16)) for i in range(16)]); break
    g2.bp(0x1,1,f'{JJP_SCR}/sv5/_b.txt')
