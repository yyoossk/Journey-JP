import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m=F.M('home',('e5',),'t8'); m.run(1500); fs=[]
fs+=m.keys('S W40 A W120 . A W90 .')
for k in ['R','R','R','R','E','B','A']: fs+=m.keys(k+' W60 .')
fs+=m.keys('B W60 B W60 . E W60 . Lb W30 . Rb W30 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t8.png',5)
