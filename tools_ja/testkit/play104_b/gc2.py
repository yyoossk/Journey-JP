from duo import *
d=Duo('gc1'); d.tagp='gc2'
d.walkto((14,18)); d.face('up')
for k in range(8):
    d.press('a',1,50); d.snap('gc2_buy%02d'%k)
    if d.ow(0) and d.ow(1): break
# buy again several times
for rep in range(3):
    for k in range(8):
        d.press('a',1,50)
        if d.ow(0) and d.ow(1): break
d.snap('gc2_buyend')
d.save('gc2')
