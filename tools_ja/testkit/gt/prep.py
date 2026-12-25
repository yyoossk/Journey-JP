# 新しい ROM で 店の前（13,13）へ（マップに入りなおす）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/gt'); from one import *
rom=sys.argv[1]
o=One(rom,f'{JJP_SCR}/gt/prize0.ss',f'{JJP_SCR}/gt/re')
o.walkto((14,20)); o.g.hold('down'); o.g.run(60); o.g.hold('none'); o.g.run(120)
o.g.hold('up'); o.g.run(40); o.g.hold('none'); o.g.run(150)
print(o.walkto((13,13)), o.pos()); o.face('down'); o.g.save_state(f'{JJP_SCR}/gt/P.ss')
print(o.walkto((13,12)), o.pos()); o.face('up'); o.g.save_state(f'{JJP_SCR}/gt/G1.ss')
for m,x in ((2,14),(3,15),(4,16)):
    o.walkto((x,12)); o.face('up'); o.g.save_state(f'{JJP_SCR}/gt/G%d.ss'%m)
