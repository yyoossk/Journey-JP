import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,re; sys.path.insert(0,f'{JJP_TK}/fixfa'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from fa import *
from charmap import enc
fs=[]
for nm in sys.argv[1].split(','):
    g=G('jp','team'); g.run(300)
    ram=g.rd(0x2020000,0x30000)
    for m in re.finditer(re.escape(enc("ミュウツー")+b"\xff"),ram):
        a=0x2020000+m.start()
        for i,b in enumerate((enc(nm)+b'\xff'*10)[:10]): g.w8(a+i,b)
    g.keys('S D A w60 A w30 A w200'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('R w60'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('R w60'); fs.append(g.sh('hd_%d'%len(fs)))
    g.keys('B w90 RB w200 A w60 A w200'); fs.append(g.sh('hd_%d'%len(fs)))
    g.close()
big(fs,f'{JJP_SCR}/fixfa/_hd.png',4,1)
