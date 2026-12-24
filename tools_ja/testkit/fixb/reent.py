# 古い ROM のステートを読みこんだあと、マップに入りなおして人のスクリプトを新しい ROM のものにする
from fb import *
import sys
src,dst=sys.argv[1],sys.argv[2]
d=Duo(src)
L=d.loc(1); p=d.pos(1)
print('exit', enter(d,14,21,dirs=('down',)), d.loc(0), d.loc(1), d.pos(1))
for g in d.G: g.hold('up'); g.run(30); g.hold('none'); g.run(160)
print('back', d.loc(0), d.loc(1), d.pos(0), d.pos(1))
d.save(dst)
