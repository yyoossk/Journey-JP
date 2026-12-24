from f import *
m=M('sf0',('jp','e5'),'sf1')
m.warp(45,0,4,5,wait=150)
for i in range(2):
    for g in m.G.values(): g.press('up',8,10); g.run(20)
m.run(100); m.keys('.')
for i in range(12): m.keys('A W80 .')
m.run(400); m.keys('.')
print(m.loc())
m.save('sf1')
m.flush('sf1',2)
