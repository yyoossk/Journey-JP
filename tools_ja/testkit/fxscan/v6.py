import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
ew=g.read(0x02000000,0x40000)
sb1=g.r32(0x3005008); print('sb1',hex(sb1))
for o in range(0,len(ew)-16,2):
    if struct.unpack_from("<H",ew,o)[0]==4 and ew[o+2:o+4]!=bytes(2) and ew[o+4:o+12]==bytes(8):
        print(hex(0x02000000+o), ew[o-8:o+12].hex())
g.close()
