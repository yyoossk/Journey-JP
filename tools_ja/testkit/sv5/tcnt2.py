from boot import *
from lib4 import *
import sys
N=int(sys.argv[1]); ROM=sys.argv[2] if len(sys.argv)>2 else '/tmp/sv5/my.gba'
g=GBA(ROM,sav='/tmp/sv5/bag.sav'); g.load_state('/tmp/sv5/base5.ss'); g.run(5)
sb1=g.r32(SB1P)
for o in range(0x1A90,0x1E00,4): g.w32(sb1+o,0)
g.w32(sb1+0x1A90,0x58455449)
for i in range(N): setslot(g,'items',i,1+i,1+i)
g.watch(0x201AC50,0x201AC60)
g.press('START'); g.run(60); g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20); g.press('A'); g.run(150)
print(N, g.r8(0x201AC59), g.r8(0x201AC58), g.r16(0x201AC58))
g.wlog('/tmp/sv5/w5.txt')
sb1=g.r32(SB1P)
print('cap', [hex(g.r16(0x200a4ac+8*i+4)) for i in range(5)])
for i in (178,179,180,181,199,200,219):
    a=slot_addr(g,'items',i); print(i, hex(g.r16(a)), g.r16(a+2)^key(g))
print([hex(g.r32(0x200a4ac+8*i)-sb1) for i in range(5)])
