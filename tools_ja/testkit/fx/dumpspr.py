import sys,struct; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(int(sys.argv[3]))
oam=g.read(0x07000000,1024,tmp='/tmp/fx/_o.bin')
tiles=[]
for i in range(128):
    a0,a1,a2=struct.unpack_from('<HHH',oam,i*8)
    if (a0>>14)==1 and (a1>>14)==3 and (a2>>12)==13 and (a0>>8)&3!=2: tiles.append(((a1&0x1ff),a2&0x3ff))
tiles.sort()
for y in range(32):
    row=''
    for x0,t0 in tiles[:2]:
        vr=g.read(0x06010000+t0*32,32*32,tmp='/tmp/fx/_v.bin') if y==0 or True else None
        for x in range(64):
            t=(y//8)*8+x//8; b=vr[t*32+(y%8)*4+(x%8)//2]
            v=(b>>4) if x&1 else (b&15)
            row+='0123456789ABCDEF'[v] if v else '.'
    print('%2d'%y,row)
