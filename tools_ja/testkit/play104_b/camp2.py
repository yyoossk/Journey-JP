from duo import *
d=Duo('cl1'); d.tagp='cp2'
lo=[live_objs(d,i) for i in range(2)]
for (x,y,lid) in ((53,21,7),(38,36,8)):
    prev,W,H=reach(d)
    c=min(prev,key=lambda c:abs(c[0]-x)+abs(c[1]-y)); d.walkto(c)
    print('objs',live_objs(d,0),live_objs(d,1))
    ok=approach(d,x,y,lid=lid); print('appr',ok)
    r=talk_until_free(d,'cp2_t%d'%lid)
print(goedge(d,'E'))
print(approach(d,16,17,lid=2))
for k in range(16):
    d.press('a',1,60); d.snap('cp2_%02d'%k)
    if k>2 and d.ow(0) and d.ow(1): break
d.save('cp2')
