from boot import *
import struct,sys
rom,ss,sbp=sys.argv[1],sys.argv[2],int(sys.argv[3],16)
g=GBA(rom); g.load_state(ss); g.run(1)
sb1=g.r32(sbp); print('sb1',hex(sb1))
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
    m=g.read(base,n,tmp='/tmp/sv5/_m%d.bin'%base)
    for o in range(0,n,4):
        v=struct.unpack_from('<I',m,o)[0]
        if sb1+0x400<=v<sb1+0x3E00 and v-sb1 in (0x560,) :
            print(hex(base+o), m[o:o+48].hex())
