import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from k import *
import struct
m=F.M('home',('e5',),'t4')
m.run(120); fs=[]
m.script(b'\xB6'+struct.pack('<HBHHBH',16,30,0,0,0,0)+b'\xB7',press=True)
m.run(60); fs+=m.keys('A W30 . W200 . W200 . A W60 . A W60 .')
fs+=m.keys('S W30 . E W30 . B W60 . Lb W60 . B W90 Rb W60 . W120 . A W60 .')
sheet([x[0] for x in fs],f'{JJP_SCR}/kitchk/t4.png',4)
