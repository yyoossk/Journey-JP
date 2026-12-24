import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
d=g.read(0x03000000,0x8000,tmp='/tmp/fixfb_w/_s.bin')
for o in range(0,0x8000,4):
    p=struct.unpack_from('<I',d,o)[0]
    if 0x02000000<=p<0x0203F000:
        b=g.read(p,8,tmp='/tmp/fixfb_w/_s2.bin')
        if b[4]==int(sys.argv[3]) and b[5]==int(sys.argv[4]): print(hex(0x03000000+o),hex(p),struct.unpack_from('<hh',b,0))
