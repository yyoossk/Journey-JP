import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
rom, st, out = sys.argv[1], sys.argv[2], sys.argv[3]
g=GBA(rom); g.load_state(st); g.hold('none')
cb0=g.r32(0x3006A1C)
for i in range(200):
    for d in ('left','right'):
        g.hold(d); g.run(16); g.hold('none'); g.run(2)
        if g.r32(0x3006A1C)!=cb0: break
    if g.r32(0x3006A1C)!=cb0: break
print(i, hex(cb0), hex(g.r32(0x3006A1C)))
g.run(600); g.shot(out+'.png'); g.save_state(out+'.ss')
g.close()
