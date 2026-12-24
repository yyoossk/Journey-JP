from f import *
m=M('home',('jp','e5'),'eg1')
setteam(m,[(132,[144,0,0,0],0),(4,[10,0,0,0],0)]+TEAM[:4])
m.warp(59,0,2,3,wait=300); m.keys('B B')
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
for i in range(10): m.keys('A W70 .')
m.save('eg1')
m.flush('eg1',2)
