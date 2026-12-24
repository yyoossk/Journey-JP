import sys
from duo import *
d=Duo(sys.argv[1])
d.press('start',1,40); d.press('up',1,30); d.press('a',1,60)
for k in range(8): d.press('down',1,20)
d.press('left',1,20)
d.press('r',1,40)
d.press('down',1,20); d.press('left',1,20)   # trainer scaling
for k in range(2): d.press('down',1,20)
d.press('right',1,20); d.press('down',1,20); d.press('right',1,20); d.snap('setopt')
d.press('b',1,60); d.press('b',1,60); d.press('b',1,60)
d.save(sys.argv[2])
