from fb import *
d=Duo('fb_pq2') if False else Duo('fb_gc')
d.walkto((13,13)); d.face('down')
for k in range(3): d.press('a',1,60)
g=d.G[1]
g.watch(0x03000000,0x03008000)
d.press('a',1,60)
g.wlog('/tmp/fixb/wlog.txt')
g.watch(0,0)
d.G[1].shot('/tmp/fixb/shots/w1.png')
