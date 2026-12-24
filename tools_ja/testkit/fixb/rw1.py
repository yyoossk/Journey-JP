import sys,os
sys.path.insert(0,'/tmp/play104_b')
os.environ['JPROM']='/tmp/fixb0.gba'
import duo
duo.D='/tmp/play104_b/'
from duo import *
d=Duo('gc3')
print(approach(d,25,19,'up'), d.pos(1))
open('/tmp/fixb/rw.txt','w').write('08F93300 08F93A00\n')
g=d.G[1]
print(g.rwatch('/tmp/fixb/rw.txt'))
for k in range(4):
    d.press('a',1,60); d.G[1].shot('/tmp/fixb/rw_%d.png'%k)
print(g.rlog('/tmp/fixb/rlog.txt'))
