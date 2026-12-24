from f import *
m=M('bill2',('jp','e5'),'bill5')
m.keys('B W30 B W30')
m.warp(62,0,4,6,wait=150)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
print({t:m.pos(t) for t in m.vers}, [ (o['x'],o['y']) for o in objs_live(m,'jp')])
for i in range(30): m.keys('A W80 .')
m.save('bill5')
m.flush('bill5',2)
