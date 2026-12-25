import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
# ui.py in.ss out.ss "KEY:n,KEY" shot.png [wait]
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_TK}/sv5'+__import__('os').environ.get('SAV','tb.sav')); g.load_state(sys.argv[1]); g.run(2)
w=int(sys.argv[5]) if len(sys.argv)>5 else 50
for k in sys.argv[3].split(','):
    if not k: continue
    if k.startswith('CALL'):
        g.call(0x82617c1, int(k[4:])); g.run(200); continue
    n=1
    if ':' in k: k,n=k.split(':'); n=int(n)
    for _ in range(n): g.press(k); g.run(w)
g.run(30); g.shot(sys.argv[4]); g.save_state(sys.argv[2])
st=g.r32(0x30054E0); print('cur',g.r8(st))
g.close()
