from boot import *
import struct,sys
rom,ss=sys.argv[1],sys.argv[2]
g=GBA(rom); g.load_state(ss); g.run(5)
g.press('START'); g.run(60)
g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
g.press('A'); g.run(120); g.shot('/tmp/sv5/bag.png')
g.save_state(ss.replace('.ss','_bag.ss'))
m=g.read(0x2000000,0x40000,tmp='/tmp/sv5/_ew.bin')
for o in range(0,0x40000-24,4):
    p0,i0,p1,i1,p2,i2=struct.unpack_from('<IiIiIi',m,o)
    if i0==0 and i1==1 and i2==2 and 0x2000000<p0<0x2040000 and p1-p0==p2-p1 and 0<p1-p0<64:
        print('list at',hex(0x2000000+o),'names',hex(p0),'stride',p1-p0)
g.close()
