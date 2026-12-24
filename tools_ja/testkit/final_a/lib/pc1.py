import sys; sys.path.insert(0,'/tmp/final_a/lib'); from j import *
j=J('/tmp/final_a/ss/v39_4.jp.ss')
o,w,b=j.events(); print('pos',j.pos()); print('bgs',b); print('objs',[(x[4],x[5],x[1]) for x in o])
