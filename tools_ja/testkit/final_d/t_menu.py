from f import *
m=M('home',('jp','e5'),'mn')
m.run(600); m.keys('B B')
m.keys('S W60 E W90 .')
for k in 'A R R R L D A B B D A'.split(): m.keys(k+' W50 .')
m.keys('B W40 B W40 B W40 B W60')
m.flush('quest',cols=2)
