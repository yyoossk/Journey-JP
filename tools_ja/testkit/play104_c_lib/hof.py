import sys; sys.path.insert(0,'/tmp/play104_c/lib')
from nav2 import *
D=Dual(state=sys.argv[1],tag='hof')
ps=[]
for k in range(int(sys.argv[3])):
    D.press('a'); D.run(110)
    ps.append(D.shot(sys.argv[2]))
    if k%10==9: print(k, D.loc(), [hex(cb2(g)) for g in D.G], flush=True)
    if k%40==39: D.save('/tmp/play104_c/ss/%s_%d'%(sys.argv[2],k))
for j in range(0,len(ps),40): sheet(ps[j:j+40],'/tmp/play104_c/shots/%s_%02d.png'%(sys.argv[2],j//40))
D.save('/tmp/play104_c/ss/%s_end'%sys.argv[2])
