import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/gt'); sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from one import *
from gacha_draw import setbet
import v105_gacha as G
m=int(sys.argv[1]); bet=[int(c) for c in sys.argv[2]]; out=sys.argv[3]
o=One(f'{JJP_SCR}/gacha.gba',f'{JJP_SCR}/gt/G%d.ss'%m,out)
o.press('a',30)
for k in range(6): o.g.run(30)
setbet(o,bet); o.snap('m%d_bet'%m)
c0=o.coins()
o.press('a',4)
sp=set()
for k in range(400):
    o.g.run(5)
    p=o.g.r32(0x200A44C)
    if p: 
        v=o.g.r16(p+0x1C)
        if v: sp.add(v)
    if k%40==0: o.snap('m%d_%03d'%(m,k))
pool=G.POOLS_V105[m-1]
print('machine',m,'coins',c0,'->',o.coins(),'species',sp,'in pool',[s in pool for s in sp])
o.g.save_state(out+'/m%d_end.ss'%m)
