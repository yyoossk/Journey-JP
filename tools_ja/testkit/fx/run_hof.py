import sys; sys.path.insert(0,'/tmp/play104_c/lib')
import d
d.JP=sys.argv[1]; d.OUT='/tmp/fx/shots'
from d import *
import d as dd
D=dd.Dual(state='/tmp/play104_c/ss/champ1',tag='hof')
for k in range(60):
    D.press('a'); D.run(110)
    D.shot('h%02d'%k)
D.save('/tmp/fx/hof60')
