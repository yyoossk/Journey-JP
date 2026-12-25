import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
m=F.M('home',('e5',),'t15'); m.run(60); fs=[]
m.warp(35,81,17,2,wait=400)
fs+=m.keys('. S W40 . B W40 S W40 D W20 A W90 A W40 . B W40 B W40 B W60')
# give party with Lugia knowing flash
F.setteam(m)
fs+=m.keys('S W40 D W20 A W90 D W20 D W20 D W20 A W40 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t15.png',4)
