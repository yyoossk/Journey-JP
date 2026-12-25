import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from duo import *
d=Duo()
d.G[0].load_state(f'{JJP_SCR}/play104_b/t3_en.ss'); d.G[1].load_state(f'{JJP_SCR}/play104_b/t3_jp.ss')
d.press('b',3)
d.tele(37,23,17,2)
for k,n in (('down',16),('down',16),('down',16),('left',16),('left',16),('down',40)):
    for g in d.G: g.hold(k); g.run(n); g.hold('none'); g.run(10)
d.run(250)
print(d.pos(0),d.pos(1),d.loc(0),d.loc(1))
d.snap('s0'); d.save('r5')
