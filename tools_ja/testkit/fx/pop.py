import sys; sys.path.insert(0,'/tmp/play104_c/lib')
import d
d.JP=sys.argv[1]; d.OUT='/tmp/fx/shots'
import d as dd
from d import sheet
D=dd.Dual(state='/tmp/play104_c/ss/'+sys.argv[2],tag='p')
ps=[]
for k in range(int(sys.argv[3])):
    D.press('a'); D.run(int(sys.argv[4]))
    ps.append(D.shot('p%s_%02d'%(sys.argv[2],k)))
    D.save('/tmp/fx/ss_%s_%02d'%(sys.argv[2],k))
sheet(ps,'/tmp/fx/pop_%s.png'%sys.argv[2],cols=3)
