from f import *
m=M('home',('jp','e5'),'ball')
m.warp(35,59,7,7,wait=200); m.keys('B .')
for t in m.G: print(t,[ (o['lid'],o['x'],o['y'],hex(o['flag'])) for o in map_events(m,t)['objs']])
for g in m.G.values(): g.press('up',3,10); g.run(6)
for i in range(6): m.keys('A W40 .')
for t in m.G: print(t,'flag4d2',m.getflag(t,0x4d2))
m.flush('mball',2)
