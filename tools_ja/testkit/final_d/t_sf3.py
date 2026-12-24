from f import *
m=M('sf0',('jp','e5'),'sf3')
m.warp(45,0,5,4,wait=150)
for g in m.G.values(): g.hold('up'); g.run(24); g.hold('none'); g.run(60)
print(m.loc())
for i in range(12): m.keys('A W80 .')
m.run(400); m.keys('.')
print(m.loc())
m.save('sf3')
