"""python3 tc.py IN OUT grp num x y : 家の中から出口の行き先を書きかえて移動（テスト用）"""
import sys
from duo import *
d = Duo(sys.argv[1]); grp, num, x, y = map(int, sys.argv[3:7])
d.tele(grp, num, x, y)
wt = sorted(d.warptiles(1), key=lambda c: abs(c[0]-d.pos(1)[0])+abs(c[1]-d.pos(1)[1]))
print('warps', wt)
L = d.loc(1)
for w in wt:
    r = d.walkto(w, maxsteps=200)
    for dd in ('down','up','left','right'):
        if d.loc(1) != L: break
        for g in d.G: g.hold(dd); g.run(24); g.hold('none'); g.run(10)
        d.run(100)
    if d.loc(1) != L: break
d.run(200)
if d.loc(0) == L:
    d._follow(0, w)
    for dd in ('down','up','left','right'):
        if d.loc(0) != L: break
        g=d.G[0]; g.hold(dd); g.run(24); g.hold('none'); g.run(110)
d.run(100)
print('now', d.loc(0), d.pos(0), d.loc(1), d.pos(1))
d.snap('tc_'+sys.argv[2]); d.save(sys.argv[2])
