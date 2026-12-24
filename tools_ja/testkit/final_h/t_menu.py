from f import *
m=M('home',('jp','e5'),'mn'); reenter(m)
m.run(300); m.keys('B B')
m.keys('S W60 .')
for i in range(10): m.keys('D W30 .')
m.keys('E W90 .')
for k in 'A R R R L D A B B D A'.split(): m.keys(k+' W50 .')
m.keys('B W40 B W40 B W40 B W60')
m.flush('menu',cols=2)
