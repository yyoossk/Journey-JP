import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(f'{JJP_SCR}/bb/ng_camo.ss')
J=0x03000AD8
for i in range(400):
    g.press('a',6,20); g.run(20)
    j=g.r32(J)
    if j and g.r32(j+4)==0x314E524A:
        sb1=g.r32(0x030054DC); print('JRN ok at',i,'flag byte',hex(g.r8(sb1+0x130D)),'stash',hex(g.r8(0x0203FFF2))); break
for k in range(100): g.press('a',6,20); g.run(20)
sb1=g.r32(0x030054DC); print('later flag byte',hex(g.r8(sb1+0x130D)))
g.shot('s/t7.png'); g.save_state(f'{JJP_SCR}/bb/ng_camo_game.ss')
