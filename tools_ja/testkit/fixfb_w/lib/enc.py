import sys,collections; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
st,g_,n_,x_,y_,N=sys.argv[1],*map(int,sys.argv[2:7])
j=J(st); j.warp(g_,n_,x_,y_,250); j.setvar(0x4020,0)
w,h,M=j.layout(); x0,y0=j.pos()
print('start',j.pos(),'behavior',hex(M[(y0+7)*w+x0+7]))
c=collections.Counter(); it=0
while sum(c.values())<N and it<4000:
    it+=1
    j.step('left' if (it//2)%2 else 'right')
    if not j.ow():
        j.run(300)
        if j.g.r32(CB2)==0x808e799:
            sp=j.g.r16(0x2002d4c+0x8c*1); c[sp]+=1
            if sum(c.values())==1: j.shot('enc_%d_%d'%(g_,n_))
            for k in range(40):
                j.press('b',20)
            # run: select にげる
            for k in range(60):
                if j.ow(): break
                j.press('down',10); j.press('right',10); j.press('a',40)
            j.warp(g_,n_,x_,y_,200); j.setvar(0x4020,0)
print(c)
