import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
# python3 walk.py rom in.ss out 'D60 L30 A B W60'
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
m={'U':'up','D':'down','L':'left','R':'right'}
for st in sys.argv[4].split():
    k=st[0]; n=int(st[1:] or 1)
    if k in m: g.hold(m[k]); g.run(n); g.hold('none'); g.run(6)
    elif k=='W': g.run(n)
    else:
        for _ in range(n): g.press({'A':'a','B':'b','S':'start','E':'select','r':'r','l':'l'}[k],6,24); g.run(20)
g.shot(sys.argv[3]+'.png'); g.save_state(sys.argv[3]+'.ss')
