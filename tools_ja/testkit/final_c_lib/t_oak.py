from f import *
m=M('home',('jp','e5'),'oak')
m.warp(38,3,6,4,wait=200); m.keys('B .')
for t in m.G: print(t,[ (o['lid'],o['x'],o['y']) for o in map_events(m,t)['objs']])
for t,g in m.G.items():
    s=m.sb1(t)
    for i in range(19): g.w8(s+0x360D+i,0xFF)
for g in m.G.values(): g.press('up',3,10); g.run(6)
for i in range(16): m.keys('A W40 .')
m.flush('oak',2)
