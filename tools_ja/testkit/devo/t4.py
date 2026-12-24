from f import *
import sys
v=sys.argv[1]; nick=sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='-' else ''
rom=sys.argv[3] if len(sys.argv)>3 else None
tr=int(sys.argv[4]) if len(sys.argv)>4 else 0x66
tag='br_%s_%s'%(v,nick or 'def')+(sys.argv[5] if len(sys.argv)>5 else '')
if rom: V[v]['rom']=rom
m=M('home2',(v,),tag)
setteam(m,[(6,[150,0,0,0],0),(150,[540,396,58,105],0)]); m.keys('W30')
g=m.G[v]
P=V[v]['party']
def sp0(s=0):
    mm=m.rd(v,P+100*s,100); pers,ot=struct.unpack_from('<II',mm,0); key=pers^ot
    off=0 if v=='e5' else 12*ORDER[0][pers%24]
    w=struct.unpack_from('<I',mm,0x20+off)[0]^key
    return w&0x7ff, mm[8:18].hex(), struct.unpack_from('<HH',mm,0x56), mm[0x54], struct.unpack_from('<I',mm,0x50)[0]
if nick:
    nb=bytes.fromhex(nick)
    for i,b in enumerate((nb+b'\xff'*10)[:10]): g.w8(P+8+i,b)
if v=='jp':
    j=g.r32(0x03000AD8); a=j+0x63A; g.w8(a,g.r8(a)|2)
print('start',sp0())
m.warp(35,76,6,6,wait=150); g.press('up',3,10); g.run(5)
for k in range(12):
    g.press('a',8,20); g.run(40)
    if not m.in_ow(v): print('battle at',k); break
m.run(400)
b=V[v]['bmons']; fs=[]; done=None
for k in range(120):
    if done is None and g.r16(b)==6 and g.r16(b+0x2A)>1: g.w16(b+0x2A,1)
    if done is not None:
        g.w16(b+0xC,53)
        if g.r16(b+0x8c+0x2A)>1: g.w16(b+0x8c+0x2A,1)
    g.press('a',8,20); g.run(40)
    f='%s/%s_%02d.png'%(SH,tag,k); g.shot(f); fs.append(f)
    if g.r16(b)==5 and done is None:
        done=k; print('devolved at',k,sp0())
        print('bm1', m.rd(v,b,0x8c).hex())
    if m.in_ow(v) and k>3: print('ow at',k); break
g.run(100)
sheet([[f] for f in fs],SH+'/%s.png'%tag,cols=6)
print('end',sp0(),sp0(1))
