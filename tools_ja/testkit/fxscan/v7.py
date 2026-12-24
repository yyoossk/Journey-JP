import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
for base,n in ((0x02000000,0x40000),(0x03000000,0x8000)):
    m=g.read(base,n)
    for o in range(0,n-8,2):
        if struct.unpack_from('<H',m,o)[0]==969:
            print(hex(base+o), m[o-8:o+24].hex())
g.close()
