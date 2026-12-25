import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m=F.M('home',('e5',),'t2')
m.run(120); fs=[]
fs+=m.keys('S W40 D W20 A W90 . A W40 .')
fs+=m.keys('A W90 . Rb W30 . Rb W30 . A W30 . B W60 B W60 B W60 B W60 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t2.png',4)
m2=F.M('home',('e5',),'t2b'); m2.run(120); fs=[]
fs+=m2.keys('S W40 U W20 A W90 .')
for i in range(30):
    fs+=m2.keys('D W8 .')
fs+=m2.keys('Rb W30 .')
for i in range(30):
    fs+=m2.keys('D W8 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t2b.png',8)
