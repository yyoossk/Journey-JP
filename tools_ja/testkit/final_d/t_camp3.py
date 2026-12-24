from f import *
m=M('camp0',('jp','e5'),'camp3')
m.G['jp'].run(1500)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
m.keys('A W60 A W60 A W60 A W90')
m.save('campmenu')
m.keys('D W30 . A W90 .')
for k in 'R R R D D A'.split(): m.keys(k+' W40 .')
m.flush('camp3',cols=2)
