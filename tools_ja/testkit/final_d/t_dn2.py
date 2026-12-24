from f import *
m=M('home',('jp','e5'),'dn2')
m.warp(37,22,20,10,wait=200); m.keys('B B')
m.keys('S W60 D W30 D W30 D W30 D W30 A W120 .')
m.save('dn0')
for k in 'A W300 . A W300 . E . D . D . B . B .'.split(' '):
    m.keys(k)
m.flush('dn2',2)
