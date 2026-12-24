from f import *
m=M('home2',('jp','e5'),'fos')
m.warp(46,4,12,4); m.keys('B')
pass
m.keys('B B')
for g in m.G.values(): g.press('up',3,10); g.run(10)
m.shot()
for i in range(16): m.keys('A W20 .')
m.flush('fossil1')
m.save('fos1')
