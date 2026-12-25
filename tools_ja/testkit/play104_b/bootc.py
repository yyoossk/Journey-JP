import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
from duo import *
from gba import GBA
d = Duo.__new__(Duo); d.log=[]
d.G=[GBA(EN,f'{JJP_SCR}/pb/t3c_en.sav'), GBA(JP,f'{JJP_SCR}/pb/t3c.sav')]
d.tmp=[D+'_t%d_%d.bin'%(os.getpid(),i) for i in range(2)]
d.run(600)
for i in range(12):
    d.press('a',1,60)
d.run(300)
print(d.loc(0),d.pos(0),d.loc(1),d.pos(1), d.ow(0), d.ow(1))
d.snap('c_boot'); d.save('c0')
