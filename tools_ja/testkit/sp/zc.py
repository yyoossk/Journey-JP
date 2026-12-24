import numpy as np, re
d=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
z=np.load('/tmp/sp/ptrs.npz'); pos,tg=z['pos'],z['tg']
code=(pos%4==0)&(pos<0x2DD508)
for mm in sorted(re.finditer(rb'\x00{8192,}',d),key=lambda m:m.start()-m.end()):
    s,e=mm.start(),mm.end()
    sel=code&(tg>=s-0x2000)&(tg<e)
    print(hex(s),hex(e),e-s,[(hex(int(p)),hex(int(t))) for p,t in zip(pos[sel][:6],tg[sel][:6])], int(sel.sum()))
