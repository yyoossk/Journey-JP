import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/trs21.ss')
for t in range(22,36):
    k='START' if t%7==6 else 'A'
    g.save_state(f'{JJP_SCR}/sv5/pre_t.ss')
    g.press(k)
    cb=g.r32(0x3006A18+4)
    if cb==0x81c9049: print('during press t',t); break
    for f in range(26):
        g.save_state(f'{JJP_SCR}/sv5/pre_f.ss')
        g.run(1)
        cb=g.r32(0x3006A18+4)
        if cb==0x81c9049: print('t',t,'f',f); raise SystemExit
    print(t,hex(cb))
