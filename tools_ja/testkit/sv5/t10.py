from boot import *
from lib4 import *
import struct,sys
rom,ss,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
g=GBA(rom); g.load_state(ss); g.run(5)
sb1=g.r32(SB1P)
g.w32(sb1+0x1A90,0x58455449)
for i in range(n): setslot(g,'items',i,1+i,1+i%99)
g.press('START'); g.run(60)
g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
g.press('A'); g.run(120); g.shot('/tmp/sv5/bag.png')
m=g.read(0x2000000,0x40000,tmp='/tmp/sv5/_ew.bin')
for o in range(0,0x40000-24,4):
    p0,i0,p1,i1,p2,i2=struct.unpack_from('<IiIiIi',m,o)
    if i0==0 and i1==1 and i2==2 and 0x2000000<p0<0x2040000 and p1-p0==p2-p1 and 0<p1-p0<64:
        print('list at',hex(0x2000000+o),'names',hex(p0),'stride',p1-p0)
        for k in range(n-2,n+3): print(k, m[o+8*k:o+8*k+8].hex())
print(hex(g.r32(0x200352C)))
g.save_state('/tmp/sv5/bag_full.ss')
g.close()
