import sys; sys.path.insert(0,'/tmp/play104_c/lib')
from nav2 import *
D=Dual(state='/tmp/play104_c/ss/home',tag='sw')
for spec in sys.argv[1].split(';'):
    grp,num,x,y=map(int,spec.split(','))
    nm='m%d_%d'%(grp,num)
    warp_home(D,grp,num,x,y)
    print('MAP',nm,D.loc(),flush=True)
    D.shot(nm+'_arrive')
    try: print(sweep(D,nm),flush=True)
    except Exception as e: print('ERR',e,flush=True)
    D.save('/tmp/play104_c/ss/'+nm)
