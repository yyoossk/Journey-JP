import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from lib4 import *
import sys
N=int(sys.argv[1]); ROM=sys.argv[2] if len(sys.argv)>2 else f'{JJP_SCR}/sv5/my.gba'
g=GBA(ROM,sav=f'{JJP_SCR}/sv5/bag.sav'); g.load_state(f'{JJP_SCR}/sv5/base5.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1A90,0x1E00,4): g.w32(sb1+o,0)
g.w32(sb1+0x1A90,0x58455449)
for i in range(N): setslot(g,'items',i,1+i,1+i)
g.watch(0x201AC50,0x201AC60)
g.press('START'); g.run(60); g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20); g.press('A'); g.run(150)
print(N, g.r8(0x201AC59), g.r8(0x201AC58), g.r16(0x201AC58))
g.wlog(f'{JJP_SCR}/sv5/w5.txt')
sb1=g.r32(SB1P)
print('cap', [hex(g.r16(0x200a4ac+8*i+4)) for i in range(5)])
for i in (178,179,180,181,199,200,219):
    a=slot_addr(g,'items',i); print(i, hex(g.r16(a)), g.r16(a+2)^key(g))
print([hex(g.r32(0x200a4ac+8*i)-sb1) for i in range(5)])
