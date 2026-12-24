import numpy as np, re
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
z=np.load('/tmp/sp/ptrs.npz'); pos,tg=z['pos'],z['tg']
keep=(pos%4==0)|((pos>=0x2DD508)&(pos<0x49D5E8))
pos,tg=pos[keep],tg[keep]
o=np.argsort(tg); tgs,poss=tg[o],pos[o]
np.savez('/tmp/sp/ptrs2.npz',pos=pos,tg=tg)
def info(s,e):
    i=np.searchsorted(tgs,s); j=np.searchsorted(tgs,e)
    inside=[(hex(int(poss[k])),hex(int(tgs[k]))) for k in range(i,min(j,i+4))]
    return j-i,inside,hex(int(tgs[i-1])),s-int(tgs[i-1]),hex(int(poss[i-1]))
for b in (b'\x00',b'\xff'):
  runs=[(mm.start(),mm.end()) for mm in re.finditer(re.escape(b)+b'{2048,}',d)]
  for s,e in sorted(runs,key=lambda t:t[0]-t[1])[:45]:
    print(b.hex(),hex(s),hex(e),e-s,info(s,e))
