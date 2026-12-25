import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
import d
d.JP=sys.argv[1]; d.OUT=f'{JJP_SCR}/fx/shots'
from d import *
import d as dd
D=dd.Dual(state=f'{JJP_SCR}/play104_c/ss/champ1',tag='hof')
for k in range(60):
    D.press('a'); D.run(110)
    D.shot('h%02d'%k)
D.save(f'{JJP_SCR}/fx/hof60')
