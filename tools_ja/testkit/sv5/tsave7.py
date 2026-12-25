import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from lib4 import *
import struct
d=open(f'{JJP_SCR}/sv5/full.gba','rb').read()
t=struct.unpack_from('<I',d,0x100DC8)[0]-0x8000000-4
tmids=[struct.unpack_from('<H',d,t+4*i)[0] for i in range(1,227)]
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/sv7.sav'); g.load_state(f'{JJP_SCR}/sv5/base7.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1A90,0x1D90,4): g.w32(sb1+o,0)
for o in range(0x36A0,0x3930,4): g.w32(sb1+o,0)
g.w32(sb1+0x1A90,0x58455449); g.w32(sb1+0x36A0,0x58454D54)
for i in range(220): setslot(g,'items',i,1+i%200,1+i)
for i in range(226): setslot(g,'tm',i,tmids[i],1)
def dump(g):
    return [(g.r16(slot_addr(g,'items',i)), g.r16(slot_addr(g,'items',i)+2)^key(g)) for i in range(220)]+[(g.r16(slot_addr(g,'tm',i)), g.r16(slot_addr(g,'tm',i)+2)^key(g)) for i in range(226)]
before=dump(g)
print(g.call(0x8220F0D, 0)); g.run(30)
g.close()
g=boot(f'{JJP_SCR}/sv5/full.gba',f'{JJP_SCR}/sv5/sv7.sav','z')
for i in range(15): g.press('B'); g.run(40)
after=dump(g)
print('same', before==after, sum(1 for a,b in zip(before,after) if a!=b))
g.shot(f'{JJP_SCR}/sv5/s2.png')
