import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,random; sys.path.insert(0,f'{JJP_TK}/fixfa'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja'); from fa import *
from charmap import enc
g=G('jp','wb1_after'); g.run(60)
ram=g.rd(0x2020000,0x30000)
import re
for m in re.finditer(re.escape(enc("ミュウツー")+b"\xff"),ram):
    a=0x2020000+m.start(); print(hex(a))
    for i,b in enumerate((enc(sys.argv[1])+b"\xff"*10)[:10]): g.w8(a+i,b)
random.seed(3)
fs=[]
for i in range(300):
    d=random.choice(['up','down','left','right']); g.hold(d); g.run(16); g.hold('none'); g.run(2)
    if i%10==0:
        pass
    if g.r16(0x4000000)&0x0400 and g.r16(0x400000A)==0 : pass
# just take shots periodically
for k in range(40):
    g.run(30); fs.append(g.sh('bt%02d'%k)); g.press('a',6,10)
big(fs[:40],f'{JJP_SCR}/fixfa/_bt.png',8,1)
