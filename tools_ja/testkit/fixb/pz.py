from fb import *
d=Duo('fb_gc')
print(d.walkto((13,13)), d.pos(1)); d.face('down')
for k in range(4):
    d.press('a',1,60); d.snap('pq_%02d'%k)
d.save('fb_pq')
for k in range(3):
    d.press('down',1,20)
d.press('a',1,60); d.snap('pq_l1')
