import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import struct
m=F.M('home',('e5',),'t5')
m.run(120); fs=[]
m.script(b'\xB6'+struct.pack('<HBHHBH',16,30,0,0,0,0)+b'\xB7',press=True)
m.run(60); fs+=m.keys('A W30 W400 A W60 A W200 A W60 . S W40 . S W40 . B W40 B W40')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t5.png',3)
m2=F.M('home',('e5',),'t5b'); m2.run(120); fs=[]
fs+=m2.keys('S W40 D W20 A W90 A W40 A W90')
for i in range(6):
    fs+=m2.keys('. D W40')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t5b.png',3)
