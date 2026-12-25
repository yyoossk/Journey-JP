import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from nav2 import *
D=Dual(state=f'{JJP_SCR}/play104_c/ss/home',tag='sw')
for spec in sys.argv[1].split(';'):
    grp,num,x,y=map(int,spec.split(','))
    nm='m%d_%d'%(grp,num)
    warp_home(D,grp,num,x,y)
    print('MAP',nm,D.loc(),flush=True)
    D.shot(nm+'_arrive')
    try: print(sweep(D,nm),flush=True)
    except Exception as e: print('ERR',e,flush=True)
    D.save(f'{JJP_SCR}/play104_c/ss/'+nm)
