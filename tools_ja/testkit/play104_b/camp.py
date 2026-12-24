from duo import *
d=Duo('pz1'); d.tagp='cp'
print(d.loc(1))
# go back to Celadon via exit (prize room exit puts us off-map) -> instead load cl1
d.load('cl1'); print(d.loc(1), d.pos(1))
print(goedge(d,'E'), d.loc(1))
print(approach(d,16,17,lid=2), d.pos(0), d.pos(1))
for k in range(30):
    d.press('a',1,60); d.snap('cp_%02d'%k)
    if k>2 and d.ow(0) and d.ow(1): break
d.save('cp1')
