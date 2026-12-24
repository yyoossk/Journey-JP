from f import *
m=M('home',('jp','e5'),'sf0')
m.warp(45,0,-1,-1,wid=0,wait=300)
for t in m.vers:
    g=m.G[t]; ev=g.r32(V[t]['hdr']+4); e=m.rd(t,ev,20); nc=e[2]; P=struct.unpack_from('<IIII',e,4)
    cd=m.rd(t,P[2],16*nc)
    print(t,m.loc()[t],[struct.unpack_from('<hhBBHH',cd,16*k) for k in range(nc)], map_events(m,t)['warps'])
m.save('sf0')
