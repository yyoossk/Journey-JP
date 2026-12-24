from fb import *
import sys
d=Duo('r5h'); d.tagp='trd'
# 出て 入りなおす（人の スクリプトを 新しい ROM のものに）
for g in d.G: g.hold('down'); g.run(30); g.hold('none'); g.run(160)
print('out', d.loc(0), d.loc(1), d.pos(1))
for g in d.G: g.hold('up'); g.run(30); g.hold('none'); g.run(160)
print('in', d.loc(0), d.loc(1), d.pos(1))
setspecies(d,0,301)
print(approach(d,5,6,lid=1))
step=0
for k in range(120):
    inmenu=[d.G[i].r32(CB2)!=CB2_OW for i in range(2)]
    if all(inmenu) and step==0:
        d.run(60); d.snap('trd_m%02d'%k)
        d.press('a',1,40); d.snap('trd_sel2')
        d.press('a',1,40); d.snap('trd_sel3')
        step=1; continue
    for g in d.G: g.press('a',6,10); g.run(70)
    d.snap('trd_%03d'%k)
    if k>2 and d.ow(0) and d.ow(1): break
d.save('fb_trd')
