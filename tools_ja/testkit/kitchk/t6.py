import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
fs=[]
for st in ['eg7','sf0','dn0']:
    try:
        m=F.M(st,('e5',),'t6'+st); m.run(60)
        fs+=m.keys('. B W30 B W30 S W40 D W20 A W90 . A W40 A W90 R W40 .')
        m.keys('D W40 .')
        fs+=m.keys('D W40 .')
    except Exception as e: print(st,e)
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t6.png',4)
