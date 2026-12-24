import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
m=g.read(0x02013800,0x1000)
for o in range(0,0x1000,32):
    print(hex(0x02013800+o), m[o:o+32].hex())
g.close()
