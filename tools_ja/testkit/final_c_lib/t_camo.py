from f import *
import sys
v=sys.argv[1]; on=int(sys.argv[2])
m=M('home2',(v,),'camo')
setteam(m,[(150,[540,396,58,105],0),(6,[53,89,0,0],0)]); m.keys('W30')
if on: m.setflag(0x4EF)
wild(m,18,60,0,20,60,0); m.run(500)
g=m.G[v]; b=V[v]['bmons']
for k in range(30):
    g.run(30)
    sp=g.r16(b)
    if sp: break
print(v,on,'mon0',g.r16(b),'types',list(m.rd(v,b+0x21,4)), 'mon1',g.r16(b+0x8c*2),list(m.rd(v,b+0x8c*2+0x21,4)),'enemy',g.r16(b+0x8c),list(m.rd(v,b+0x8c+0x21,4)))
