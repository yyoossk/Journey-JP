import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba',sav=f'{JJP_SCR}/sv5/ng.sav'); g.load_state(sys.argv[1])
for k in sys.argv[2].split(','):
    if k: g.press(k); g.run(30)
g.shot(f'{JJP_SCR}/sv5/ngl.png')
prev=None
for t in range(int(sys.argv[4])):
    for i in range(5): g.press('A'); g.run(30)
    sb1=g.r32(0x30054DC)
    v=g.read(sb1+0x1D10,8,tmp=f'{JJP_SCR}/sv5/_q.bin').hex() if 0x2000000<=sb1<0x2040000 else None
    if v!=prev: print(t, hex(sb1), v); prev=v; g.save_state(f'{JJP_SCR}/sv5/ngt%d.ss'%t)
g.shot(f'{JJP_SCR}/sv5/ngend.png')
g.save_state(sys.argv[3])
g.close()
