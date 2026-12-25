# python3 q.py state "seq" name [outstate]   -> sheet shots/<name>.png of every step
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from d import *
D=Dual(state=sys.argv[1],tag=sys.argv[3])
seq=sys.argv[2]
ps=D.seq(seq, shoot='.' not in seq.split(), name=sys.argv[3])
sheet(ps,f'{JJP_SCR}/play104_c/shots/%s.png'%sys.argv[3])
if len(sys.argv)>4: D.save(sys.argv[4])
print(D.loc())
