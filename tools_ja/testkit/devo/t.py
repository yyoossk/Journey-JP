from f import *
import sys
v=sys.argv[1]; nick=sys.argv[2] if len(sys.argv)>2 else ''
tag='rv_%s_%s'%(v,nick or 'def')
if v=='jp' and len(sys.argv)>3: V['jp']['rom']=sys.argv[3]
m=M('home2',(v,),tag)
setteam(m,[(6,[150,0,0,0],0),(150,[540,396,58,105],0)]); m.keys('W30')
g=m.G[v]
P=V[v]['party']
if nick:
    nb=bytes.fromhex(nick)
    for i,b in enumerate((nb+b'\xff'*10)[:10]): g.w8(P+8+i,b)
if v=='jp':
    j=g.r32(0x03000AD8); a=j+0x63A; g.w8(a,g.r8(a)|2)
wild(m,18,90); m.run(400)
b=V[v]['bmons']; fs=[]
print('bm0', m.rd(v,b,0x8c).hex())
for k in range(70):
    if g.r16(b)==6 and g.r16(b+0x2A)>1: g.w16(b+0x2A,1)
    g.press('a',8,20); g.run(40)
    f='%s/%s_%02d.png'%(SH,tag,k); g.shot(f); fs.append(f)
    if g.r16(b)==5 and 'done' not in dir():
        done=k; print('devolved at',k)
        print('bm1', m.rd(v,b,0x8c).hex())
        print('party0', m.rd(v,P,100).hex())
    if 'done' in dir() and k>done+14: break
    if m.in_ow(v): break
sheet([[f] for f in fs],SH+'/%s.png'%tag,cols=6)
print('bmE', m.rd(v,b,0x8c).hex())
print('partyE', m.rd(v,P,100).hex())
