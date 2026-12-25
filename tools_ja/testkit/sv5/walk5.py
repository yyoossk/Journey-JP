import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import sys
rom=sys.argv[5] if len(sys.argv)>5 else f'{JJP_ROOT}/roms/journey_v105.gba'
g=GBA(rom,sav=f'{JJP_SCR}/sv5/ng5.sav'); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[3].split(','):
    if not k: continue
    n=1
    if ':' in k: k,n=k.split(':'); n=int(n)
    for _ in range(n): g.press(k,8,16); g.run(10)
g.run(40); g.shot(sys.argv[4]); g.save_state(sys.argv[2])
