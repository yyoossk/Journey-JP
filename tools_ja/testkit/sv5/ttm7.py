from boot import *
from lib4 import *
import struct,sys
d=open('/tmp/sv5/full.gba','rb').read()
tmids=[]
# 新しい gTMHMItemMoveIds を 定数 0x100DC8 から
t=struct.unpack_from('<I',d,0x100DC8)[0]-0x8000000-4
for i in range(1,227): tmids.append(struct.unpack_from('<HH',d,t+4*i))
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/b6.sav'); g.load_state('/tmp/sv5/base7.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1CEC,0x1D90,4): g.w32(sb1+o,0)
for o in range(0x36A0,0x3930,4): g.w32(sb1+o,0)
g.w32(sb1+0x36A0,0x58454D54)
for o in range(0x690,0x790,4): g.w32(sb1+o,0)
order=list(range(226))
for k,i in enumerate(order): setslot(g,'tm',k,tmids[i][0],1)
g.press('START'); g.run(60); g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20); g.press('A'); g.run(150)
for k in range(5):
    g.shot('/tmp/sv5/p%d.png'%k); g.press('RIGHT'); g.run(60)
g.save_state('/tmp/sv5/tmbag7.ss')
