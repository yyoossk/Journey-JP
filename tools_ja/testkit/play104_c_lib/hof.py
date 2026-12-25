import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from nav2 import *
D=Dual(state=sys.argv[1],tag='hof')
ps=[]
for k in range(int(sys.argv[3])):
    D.press('a'); D.run(110)
    ps.append(D.shot(sys.argv[2]))
    if k%10==9: print(k, D.loc(), [hex(cb2(g)) for g in D.G], flush=True)
    if k%40==39: D.save(f'{JJP_SCR}/play104_c/ss/%s_%d'%(sys.argv[2],k))
for j in range(0,len(ps),40): sheet(ps[j:j+40],f'{JJP_SCR}/play104_c/shots/%s_%02d.png'%(sys.argv[2],j//40))
D.save(f'{JJP_SCR}/play104_c/ss/%s_end'%sys.argv[2])
