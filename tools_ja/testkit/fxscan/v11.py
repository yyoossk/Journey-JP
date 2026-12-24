import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/bag.ss')
for k in range(8): g.press('RIGHT'); g.run(30)
for base,n in ((0x02000000,0x40000),(0x03000000,0x8000)):
    m=g.read(base,n)
    for o in range(0,n-8,2):
        if struct.unpack_from('<H',m,o)[0] in (969,960):
            print(hex(base+o), m[o-4:o+24].hex())
g.close()
