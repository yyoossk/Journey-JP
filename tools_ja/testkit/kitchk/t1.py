import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m=F.M('home',('e5',),'t1')
m.run(120); fs=[]
fs+=m.keys('. Rb W90 .')   # R in field
fs+=m.keys('B W60 B W60 . Lb W90 .')
fs+=m.keys('B W60 B W60 . S W40 . E W60 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t1.png',4)
