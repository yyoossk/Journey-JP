import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os
sys.path.insert(0,f'{JJP_TK}/play104_b')
os.environ['JPROM']=f'{JJP_SCR}/fixb0.gba'
import duo
duo.D=f'{JJP_TK}/play104_b'
from duo import *
d=Duo('gc3')
print(approach(d,25,19,'up'), d.pos(1))
open(f'{JJP_SCR}/fixb/rw.txt','w').write('08F93300 08F93A00\n')
g=d.G[1]
print(g.rwatch(f'{JJP_SCR}/fixb/rw.txt'))
for k in range(4):
    d.press('a',1,60); d.G[1].shot(f'{JJP_SCR}/fixb/rw_%d.png'%k)
print(g.rlog(f'{JJP_SCR}/fixb/rlog.txt'))
