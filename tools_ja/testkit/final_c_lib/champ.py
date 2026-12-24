from f import *
import sys
v=sys.argv[1]
m=M('after_lance',(v,),'ch'+v)
g=m.G[v]
m.warp(35,79,0,0,wait=60,wid=0)
fs=[]; k=0; bt=0
for it in range(700):
    g.press('a',8,20); g.run(60)
    if it%2==0:
        f='%s/ch_%s_%04d.png'%(SH,v,it); g.shot(f); fs.append(f)
    if not m.in_ow(v) and bt==0 and it>3:
        # battle?
        g.run(100)
        b=V[v]['bmons']
        if g.r16(b+0x8c) and g.r16(b+0x2A):
            bt=1; fs+=battle_loop(m,v,'chb_'+v,maxp=500,every=3)
            m.save('after_champ')
    if it in (150,300,450): m.save('ch_%d'%it)
print(v,len(fs),hex(m.cb2(v)))
m.save('ch_end')
for p in range(0,len(fs),60): sheet([[f] for f in fs[p:p+60]],SH+'/ch_%s_%d.png'%(v,p//60),cols=6)
