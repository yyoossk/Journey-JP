import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v104.gba')
T='/tmp/play104_b/_d.bin'
def iw(st):
    g.load_state(st); g.run(1); return g.read(0x3000000,0x8000,tmp=T)
a=iw('/tmp/v104/v104_home.ss'); b=iw('/tmp/v104/bt.ss'); c=iw('/tmp/v104/saf.ss')
for o in range(0,0x8000,4):
    x,y,z=[struct.unpack_from('<I',d,o)[0] for d in (a,b,c)]
    if all(0x8000000<v<0xA000000 and v&1 for v in (x,y)) and x!=y and x==z:
        print(hex(0x3000000+o),hex(x),hex(y),hex(z))
