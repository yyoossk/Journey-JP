# 新しい ROM で 店の前（13,13）へ（マップに入りなおす）
import sys; sys.path.insert(0,'/tmp/gt'); from one import *
rom=sys.argv[1]
o=One(rom,'/tmp/gt/prize0.ss','/tmp/gt/re')
o.walkto((14,20)); o.g.hold('down'); o.g.run(60); o.g.hold('none'); o.g.run(120)
o.g.hold('up'); o.g.run(40); o.g.hold('none'); o.g.run(150)
print(o.walkto((13,13)), o.pos()); o.face('down'); o.g.save_state('/tmp/gt/P.ss')
print(o.walkto((13,12)), o.pos()); o.face('up'); o.g.save_state('/tmp/gt/G1.ss')
for m,x in ((2,14),(3,15),(4,16)):
    o.walkto((x,12)); o.face('up'); o.g.save_state('/tmp/gt/G%d.ss'%m)
