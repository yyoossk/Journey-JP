import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey_v104.gba'); g.load_state('t/lb2.ss'); g.run(2)
for base,size in ((0x2000000,0x40000),(0x3000000,0x8000)):
    d=g.read(base,size)
    for mv in (59,585,227):
        p=struct.pack('<H',mv)
        i=d.find(p)
        hits=[]
        while i>=0:
            if i%2==0: hits.append(i)
            i=d.find(p,i+1)
        print(hex(base),mv,len(hits))
    # find Blizzard followed within 8 bytes by Moonblast
    for i in range(0,size-8,2):
        a=struct.unpack_from('<H',d,i)[0]
        if a==59 and struct.unpack_from('<H',d,i+2)[0]==585: print('pair',hex(base+i), d[i-4:i+8].hex())
