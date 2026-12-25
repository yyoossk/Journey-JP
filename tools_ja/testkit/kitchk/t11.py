import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import struct
m=F.M('home',('e5',),'t11'); m.run(60)
t='e5'; g=m.G[t]
b=F.mkmon(m,t,0,150,[540,396,58,105],pers=3)
for i in range(0,100,4): g.w32(F.V[t]['party']+i, struct.unpack_from('<I',b,i)[0])
g.w8(F.V[t]['count'],1)
m.warp(37,0,8,16)
fs=[]
fs+=m.keys('. D W30 . A W60 . A W60 . A W90 . A W90 .')
fs+=m.keys('B W40 B W40 B W40 S W40 D W20 A W90 A W40 A W90 R W40 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t11.png',4)
