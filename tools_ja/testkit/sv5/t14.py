from boot import *
import struct,sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
nb=int(sys.argv[3],16); stride=int(sys.argv[4])
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp='/tmp/sv5/_ew%d.bin'%base)
  for k in (0,1):
    p=struct.pack('<I',nb+stride*k); j=m.find(p)
    while j>=0:
        print(k,'ptr at',hex(base+j), m[j-8:j+24].hex()); j=m.find(p,j+1)
