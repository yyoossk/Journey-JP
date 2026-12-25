import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/fixfa'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); from fa import *
from charmap import enc
g=G(sys.argv[1],'team'); g.run(300)
ram=g.rd(0x2020000,0x30000)
nm=enc('ミュウツー') if sys.argv[1]=='jp' else enc('MEWTWO',jp=False)
k=ram.find(nm); print(hex(0x2020000+k) if k>=0 else k)
a=0x2020000+k
new=enc(sys.argv[2]) ; new=(new+b'\xff'*10)[:10]
for i,b in enumerate(new): g.w8(a+i,b)
g.keys('S D A w60 A w30 A w200'); g.sh('nick')
