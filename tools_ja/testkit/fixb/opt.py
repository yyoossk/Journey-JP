from fb import *
d=Duo('fb_gc1')
d.press('start',1,40); d.press('up',1,30); d.press('a',1,60)
for k in range(4):
    d.snap('op_%d'%k); d.press('right',1,30)
d.snap('op_4')
