# python3 run.py instate outstate 'code'   (D, nav2 の関数が使える)
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from nav2 import *
D=Dual(state=sys.argv[1],tag=os.path.basename(sys.argv[2]))
def S(name=None): return D.shot(name)
def talk(n=8, name=None, wait=40):
    ps=[]
    for _ in range(n):
        D.press('a'); D.run(wait); ps.append(D.shot(name))
    return ps
def sh(ps,name): sheet(ps,f'{JJP_SCR}/play104_c/shots/%s.png'%name)
exec(sys.argv[3])
if sys.argv[2]!='-': D.save(sys.argv[2])
print('loc',D.loc(),'pos',pos(D.G[0]),pos(D.G[1]))
