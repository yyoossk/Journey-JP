from f import *
m=M('eg3',('jp','e5'),'eg4')
m.warp(37,34,40,28,wait=200)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
for i in range(9): m.keys('A W80 .')
m.keys('B W60 B W60')
m.save('eg4')
print({t:party_info(m,t)[:0] for t in m.vers}, {t:m.G[t].r8(V[t]['count']) for t in m.vers})
m.flush('eg4',2)
