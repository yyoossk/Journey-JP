import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(sys.argv[1]); g.run(5)
st=g.r32(0x30054E0)
if sys.argv[2]=='up': g.press('UP'); g.run(40)
key=sys.argv[3]; n=int(sys.argv[4]); seq=[]
shots=set(int(x) for x in sys.argv[5].split(',')) if len(sys.argv)>5 else set()
for i in range(n):
    g.press(key); g.run(70); seq.append(g.r8(st))
    if i in shots: g.shot(f'{JJP_SCR}/sv5/nv%d.png'%i)
print(seq); g.save_state(f'{JJP_SCR}/sv5/nav.ss')
