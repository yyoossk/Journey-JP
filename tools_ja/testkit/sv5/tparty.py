from boot import *
import struct,sys
sys.path.insert(0,'/tmp/play104_c/lib'); sys.path.insert(0,'/tmp/sv5')
from party import decode
from species import u16list
ss=sys.argv[1]; mv=int(sys.argv[2])
g=GBA('/tmp/sv5/my.gba'); g.load_state(ss); g.run(2)
d=open('/tmp/sv5/my.gba','rb').read()
for i in range(6):
    m=g.read(0x2036130+100*i,100,tmp='/tmp/sv5/_p.bin')
    sp,mvs=decode(m)
    p=struct.unpack_from('<I',d,0x9C5278+0x108*sp+0x98)[0]
    print(i,sp,mvs, mv in u16list(d,p))
