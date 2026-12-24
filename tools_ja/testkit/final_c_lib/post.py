from f import *
import sys
v=sys.argv[1]; what=sys.argv[2]
m=M('ch_end',(v,),'post'+v)
g=m.G[v]
def talk(name,n=14,fight=True):
    fs=[]
    for k in range(n):
        g.press('a',8,20); g.run(45)
        f='%s/po_%s_%s_%02d.png'%(SH,name,v,k); g.shot(f); fs.append(f)
        if not m.in_ow(v) and k>1:
            g.run(200)
            if not m.in_ow(v) and fight:
                fs+=battle_loop(m,v,'pob_%s_%s'%(name,v),maxp=200,every=2); break
    return fs
if what=='mew':
    m.warp(35,4,56,4,wait=250); g.press('up',4,10); g.run(30); g.press('up',4,10); g.run(30)
    fs=talk('mew')
elif what=='mewtwo':
    m.warp(35,74,7,13,wait=250); g.press('up',4,10); g.run(30); g.press('up',4,10); g.run(30)
    fs=talk('mewtwo')
elif what=='lose':
    m.warp(35,75,0,0,wait=400,wid=0)
    for i in range(8): g.hold('up'); g.run(20); g.hold('none'); g.run(10)
    f='%s/po_lose_%s_pre.png'%(SH,v); g.shot(f)
    fs=[f]
    for i in range(1,6): g.w16(V[v]['party']+100*i+0x56,0)
    for k in range(160):
        b=V[v]['bmons']
        if not m.in_ow(v):
            for sl in (0,):
                if g.r16(b+0x2A)>1: g.w16(b+0x2A,1)
            g.w16(b+0xC,150)
        g.press('a',8,20); g.run(45)
        if k%2==0:
            f='%s/po_lose_%s_%03d.png'%(SH,v,k); g.shot(f); fs.append(f)
        if k>20 and m.in_ow(v) and k%10==0:
            pass
    m.save('lost_'+v)
sheet([[f] for f in fs],SH+'/po_%s_%s.png'%(what,v),cols=6)
print(what,v,len(fs))
