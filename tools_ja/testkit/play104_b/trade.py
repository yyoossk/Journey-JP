"""python3 trade.py IN NAME OUT x y lid species slot"""
import sys
from duo import *
inp,name,out=sys.argv[1:4]; x,y,lid,sp,slot=map(int,sys.argv[4:9])
d=Duo(inp); d.tagp=name
setspecies(d,slot,sp)
print(approach(d,x,y,lid=lid))
shots=[]
step=0
for k in range(200):
    for i,g in enumerate(d.G):
        if g.r32(CB2)!=CB2_OW and step==0:
            pass
    inmenu=[d.G[i].r32(CB2)!=CB2_OW for i in range(2)]
    if all(inmenu) and step==0:
        d.run(60); shots.append(d.snap('%s_m%02d'%(name,k)))
        for _ in range(slot): d.press('down',1,20)
        shots.append(d.snap('%s_sel'%name))
        d.press('a',1,40); shots.append(d.snap('%s_sel2'%name))
        d.press('a',1,40); shots.append(d.snap('%s_sel3'%name))
        step=1; continue
    for g in d.G: g.press('a',6,10); g.run(70)
    shots.append(d.snap('%s_%03d'%(name,k)))
    if k>2 and d.ow(0) and d.ow(1): break
d.save(out)
print(len(shots))
