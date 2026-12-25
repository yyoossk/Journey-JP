import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/n5.ss')
prev=None
for t in range(220):
    g.press('START' if t%7==6 else 'A'); g.run(26)
    cb=g.r32(0x3006A18+4)
    if cb!=prev: print(t,hex(cb)); prev=cb; g.save_state(f'{JJP_SCR}/sv5/trs%d.ss'%t); g.shot(f'{JJP_SCR}/sv5/trs%d.png'%t)
