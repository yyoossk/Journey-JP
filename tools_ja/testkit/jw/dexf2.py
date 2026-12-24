import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v104.gba'); g.load_state('t/en_m.ss'); g.run(1)
d=g.read(0x2000000,0x40000)
N=0xa6
for o in range(0,len(d)-N):
    if d[o]&1 and (o==0 or True):
        blk=d[o:o+N]
        pc=sum(bin(b).count('1') for b in blk)
        if pc==5 and d[o+N:o+N+8]!=b'' :
            print(hex(0x2000000+o), blk[:24].hex(), [i*8+j for i,b in enumerate(blk) for j in range(8) if b>>j&1])
