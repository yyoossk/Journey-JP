"""python3 leader.py IN NAME OUT lid x y"""
import sys
from duo import *
inp,name,out,lid,x,y=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),int(sys.argv[6])
d=Duo(inp); d.tagp=name
print(approach(d,x,y,lid=lid), d.pos(0), d.pos(1))
r=talk_until_free(d,name+'_t',maxp=60)
print('talk',len(r))
d.settle()
r2=talk_until_free(d,name+'_after',maxp=20)
d.save(out)
