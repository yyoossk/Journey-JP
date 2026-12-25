import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/pre5.ss')
tot=0
for k in range(2000):
    g.bp(0x1, 20000, f'{JJP_SCR}/sv5/_b.txt'); tot+=20000
    if g.r32(0x30054DC)==0:
        print('changed by',tot); break
g2=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g2.load_state(f'{JJP_SCR}/sv5/pre5.ss')
g2.bp(0x1, tot-20000, f'{JJP_SCR}/sv5/_b.txt')
for k in range(20000):
    pc=g2.pc()
    g2.bp(0x1,1,f'{JJP_SCR}/sv5/_b.txt')
    if g2.r32(0x30054DC)==0:
        print('step',k,'pc before',hex(pc),'now',hex(g2.pc())); break
