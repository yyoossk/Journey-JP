import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
for a in (0x8000344,0x8288fb8,0x82adc6a,0x82add80,0x82b1dba,0x82b81ae,0x82bc332,0x82bd132,0x82c6090,0x82c62e4,0x82c793c,0x8000300,0x8000342,0x815ee90):
    pass
tgt=int(sys.argv[1],16)
n=g.bp(tgt, 6000000, f'{JJP_SCR}/sv5/bpr.txt'); print(hex(tgt),n, open(f'{JJP_SCR}/sv5/bpr.txt').read()[:300])
