import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from lib4 import *
import struct,sys
d=open(f'{JJP_SCR}/sv5/full.gba','rb').read()
tmids=[]
# 新しい gTMHMItemMoveIds を 定数 0x100DC8 から
t=struct.unpack_from('<I',d,0x100DC8)[0]-0x8000000-4
for i in range(1,227): tmids.append(struct.unpack_from('<HH',d,t+4*i))
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/b6.sav'); g.load_state(f'{JJP_SCR}/sv5/base7.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1CEC,0x1D90,4): g.w32(sb1+o,0)
for o in range(0x36A0,0x3930,4): g.w32(sb1+o,0)
g.w32(sb1+0x36A0,0x58454D54)
for o in range(0x690,0x790,4): g.w32(sb1+o,0)
order=list(range(226))
for k,i in enumerate(order): setslot(g,'tm',k,tmids[i][0],1)
g.press('START'); g.run(60); g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20); g.press('A'); g.run(150)
for k in range(5):
    g.shot(f'{JJP_SCR}/sv5/p%d.png'%k); g.press('RIGHT'); g.run(60)
g.save_state(f'{JJP_SCR}/sv5/tmbag7.ss')
