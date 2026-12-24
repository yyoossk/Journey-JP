# python3 run.py instate outstate 'code'   (D, nav2 の関数が使える)
import sys; sys.path.insert(0,'/tmp/play104_c/lib')
from nav2 import *
D=Dual(state=sys.argv[1],tag=os.path.basename(sys.argv[2]))
def S(name=None): return D.shot(name)
def talk(n=8, name=None, wait=40):
    ps=[]
    for _ in range(n):
        D.press('a'); D.run(wait); ps.append(D.shot(name))
    return ps
def sh(ps,name): sheet(ps,'/tmp/play104_c/shots/%s.png'%name)
exec(sys.argv[3])
if sys.argv[2]!='-': D.save(sys.argv[2])
print('loc',D.loc(),'pos',pos(D.G[0]),pos(D.G[1]))
