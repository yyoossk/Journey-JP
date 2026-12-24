from k import *
import struct
m=F.M('home',('e5',),'t10'); m.run(60)
t='e5'; g=m.G[t]
print('pos',m.pos(t), m.loc() if hasattr(m,'loc') else '')
lay=g.r32(F.V[t]['hdr']+0)  # map header: layout ptr at 0
w,h,border,mp,pt,st=struct.unpack('<iiIIII',m.rd(t,lay,24))
print(w,h,hex(pt),hex(st))
def ts(p):
    d=m.rd(t,p,24); return struct.unpack('<BBxxIIIII',d)
P=ts(pt);S=ts(st);print([hex(x) for x in P],[hex(x) for x in S])
md=m.rd(t,mp,w*h*2)
ids=[struct.unpack_from('<H',md,2*i)[0]&0x3FF for i in range(w*h)]
pa=m.rd(t,P[5],640*2); sa=m.rd(t,S[5],384*2)
def beh(mt):
    return (struct.unpack_from('<H',pa,2*mt)[0] if mt<640 else struct.unpack_from('<H',sa,2*(mt-640))[0])&0xFF
for y in range(h):
    print(''.join('%02X'%beh(ids[y*w+x]) if beh(ids[y*w+x]) else '..' for x in range(w)))
