from boot import *
import struct,sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp='/tmp/sv5/_ew%d.bin'%base)
  for o in range(0,n-16,4):
    a,b,c=struct.unpack_from('<3I',m,o); t,ms=struct.unpack_from('<HH',m,o+12)
    if a>>24 in (2,3) and b>>24==8 and c>>24==8 and t in (179,180,181,182) :
        print(hex(base+o),hex(a),hex(b),hex(c),t,ms)
        it=g.read(a,24,tmp='/tmp/sv5/_x.bin'); print('  items',it.hex())
