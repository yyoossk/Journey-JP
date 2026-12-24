from f import *
import sys
v=sys.argv[1]
m=M('home2',(v,),'rev')
setteam(m,[(6,[150,0,0,0],0),(150,[540,396,58,105],0)]); m.keys('W30')
g=m.G[v]
if v=='jp':
    j=g.r32(0x03000AD8); a=j+0x63A; g.w8(a,g.r8(a)|2); print('jrn',hex(j),g.r8(a))
wild(m,18,90); m.run(400)
b=V[v]['bmons']; fs=[]
for k in range(60):
    if g.r16(b)==6 and g.r16(b+0x2A)>1: g.w16(b+0x2A,1)
    g.press('a',8,20); g.run(40)
    f='%s/rev_%s_%02d.png'%(SH,v,k); g.shot(f); fs.append(f)
    if m.in_ow(v): break
sheet([[f] for f in fs],SH+'/rev_%s.png'%v,cols=6)
print(party_info(m,v))
