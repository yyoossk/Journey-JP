from f import *
m=M('home',('jp','e5'),'dn3')
m.warp(37,22,20,10,wait=200); m.keys('B B')
for sp in (52,276,187):
    wild(m,sp,10); m.run(400)
    for t,g in m.G.items():
        for k in range(40):
            if m.in_ow(t): break
            g.press('b',6,20); g.run(30); g.press('down',3,10); g.run(10); g.press('right',3,10); g.run(10); g.press('a',6,20); g.run(60)
    m.run(200)
print({t:m.in_ow(t) for t in m.vers})
m.save('dn3')
m.keys('S W60 D W30 D W30 D W30 D W30 A W120 .')
for k in 'R . R . R . A W200 . A W200 . E . B .'.split(' '):
    m.keys(k)
m.flush('dn3',2)
