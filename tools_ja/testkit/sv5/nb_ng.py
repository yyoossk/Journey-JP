import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import os,sys
rom=sys.argv[1]
if os.path.exists(f'{JJP_SCR}/sv5/nbx.sav'): os.remove(f'{JJP_SCR}/sv5/ngx.sav')
g=GBA(rom,sav=f'{JJP_SCR}/sv5/nbx.sav')
def A(n):
    for t in range(n):
        for i in range(5): g.press('A'); g.run(30)
A(60); g.shot(f'{JJP_SCR}/sv5/nb/n1.png')
for k in ['R']*6: g.press(k); g.run(40)
g.shot(f'{JJP_SCR}/sv5/nb/n2.png')
A(120); g.shot(f'{JJP_SCR}/sv5/nb/n3.png'); g.save_state(f'{JJP_SCR}/sv5/nb/n3.ss')
