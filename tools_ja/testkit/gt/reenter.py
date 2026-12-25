import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/gt'); from one import *
rom=sys.argv[1]; st=sys.argv[2]; out=sys.argv[3]
o=One(rom, st, f'{JJP_SCR}/gt/re')
L0=o.rd(o.sb1()+4,2)
print(o.walkto((14,20)), o.pos())
o.g.hold('down'); o.g.run(60); o.g.hold('none'); o.g.run(120)
print('out', o.rd(o.sb1()+4,2).hex(), o.pos())
o.g.hold('up'); o.g.run(40); o.g.hold('none'); o.g.run(150)
print('in', o.rd(o.sb1()+4,2).hex(), o.pos(), L0.hex())
o.snap('in')
o.g.save_state(out)
