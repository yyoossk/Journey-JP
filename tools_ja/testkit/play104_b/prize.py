from duo import *
d=Duo('gc4'); d.tagp='pz'
print(enter(d,14,21,dirs=('down','up')), d.loc(1), d.pos(1))
d.tele(44,15,4,7)
print(d.walkto((d.pos(1)[0],d.pos(1)[1]-1)), d.loc(1))
# now from Celadon: walk into any door to trigger the dynamic warp
w=[x for x in events(d)[2]]
print(d.loc(0), d.loc(1), d.pos(1))
d.save('pz0')
for x in (2,4,6):
    print(d.walkto((x,4)), d.pos(0), d.pos(1)); d.face('up')
    for k in range(14):
        d.press('a',1,60); d.snap('pz_%d_%02d'%(x,k))
        if k>1 and d.ow(0) and d.ow(1): break
    for k in range(6):
        if d.ow(0) and d.ow(1): break
        d.press('b',1,50); d.snap('pz_%d_q%02d'%(x,k))
d.save('pz1')
