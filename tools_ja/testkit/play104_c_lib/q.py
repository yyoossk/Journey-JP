# python3 q.py state "seq" name [outstate]   -> sheet shots/<name>.png of every step
import sys; sys.path.insert(0,'/tmp/play104_c/lib')
from d import *
D=Dual(state=sys.argv[1],tag=sys.argv[3])
seq=sys.argv[2]
ps=D.seq(seq, shoot='.' not in seq.split(), name=sys.argv[3])
sheet(ps,'/tmp/play104_c/shots/%s.png'%sys.argv[3])
if len(sys.argv)>4: D.save(sys.argv[4])
print(D.loc())
