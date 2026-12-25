import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
for i in range(30):
    n=g.bp(0x80000C0, 300000, f'{JJP_SCR}/sv5/bpr.txt')
    if n: print('hit at chunk',i, open(f'{JJP_SCR}/sv5/bpr.txt').read()); break
    print(hex(g.pc()), end=' ')
g.save_state(f'{JJP_SCR}/sv5/pre.ss')
