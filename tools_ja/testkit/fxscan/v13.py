import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
m=g.read(0x2014400,0x1800)
import struct
for o in range(0,len(m),4):
    v=m[o:o+4]
    if v!=bytes.fromhex('000064ac'):
        print(hex(0x2014400+o), v.hex(), struct.unpack_from('<H',v)[0], struct.unpack_from('<H',v,2)[0]^0xAC64)
g.close()
