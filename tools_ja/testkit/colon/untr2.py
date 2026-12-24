import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import dec
E_=open('roms/journey_v104.gba','rb').read()
J_=open(sys.argv[1],'rb').read()
LO,HI=0x08FA0000,0x08FB8000
res={}
import array
for a in range(0x400000,len(E_)-4,4):
    v=struct.unpack_from('<I',E_,a)[0]
    if LO<=v<HI:
        o=v-0x08000000
        if E_[o-1]!=0xFF: continue
        w=struct.unpack_from('<I',J_,a)[0]
        if not (0x08000000<=w<0x0A000000): continue
        p=w-0x08000000
        eb=E_[o:E_.index(b'\xff',o)]; jb=J_[p:J_.index(b'\xff',p)]
        if eb==jb and sum(1 for x in eb if 0xBB<=x<=0xEE)>=3:
            res.setdefault(o,[]).append(hex(a))
for o in sorted(res): print(hex(o),repr(dec(E_[o:E_.index(b'\xff',o)]))[:70],res[o][:4],len(res[o]))
print(len(res))
