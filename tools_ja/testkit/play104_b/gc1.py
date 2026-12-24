from duo import *
d=Duo('cl1'); d.tagp='gc'
print(d.loc(1), d.pos(1))
print(enter(d,35,19), d.loc(1), d.pos(1))
for x in (14,16):
    print(d.walkto((x,18)), d.pos(0), d.pos(1)); d.face('up')
    r=talk_until_free(d,'gc_c%d'%x,maxp=20)
    print(x,len(r))
d.save('gc1')
