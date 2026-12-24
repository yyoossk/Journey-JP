from duo import *
d=Duo()
d.G[0].load_state('/tmp/play104_b/t3_en.ss'); d.G[1].load_state('/tmp/play104_b/t3_jp.ss')
d.press('b',3)
d.tele(37,23,17,2)
for k,n in (('down',16),('down',16),('down',16),('left',16),('left',16),('down',40)):
    for g in d.G: g.hold(k); g.run(n); g.hold('none'); g.run(10)
d.run(250)
print(d.pos(0),d.pos(1),d.loc(0),d.loc(1))
d.snap('s0'); d.save('r5')
