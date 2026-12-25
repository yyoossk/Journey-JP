import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
fs=[]
for st in ['map_d81','map_ss10']:
    m=F.M(st,('e5',),'t9'+st); m.run(1500)
    fs+=m.keys('. S W40 . D W20 D W20 D W20 A W120 . A W120 . B W60 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t9.png',5)
