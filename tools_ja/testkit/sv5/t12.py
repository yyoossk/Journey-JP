from boot import *
import struct,sys
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state('/tmp/sv5/bag_full.ss'); g.run(2)
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp='/tmp/sv5/_ew%d.bin'%base)
  for o in range(0,n-24,4):
    a=struct.unpack_from('<6I',m,o)
    # pattern: x,k,y,k+1,z,k+2 with ptr like
    if a[3]==a[1]+1 and a[5]==a[1]+2 and a[1]<4 and a[0]>>24 in (2,3,8,9) and a[2]>>24 in (2,3,8,9) and a[0]!=a[2]:
        print(hex(base+o),[hex(x) for x in a])
