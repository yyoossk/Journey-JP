from f import *
m=M('home',('jp','e5'),'dn')
m.warp(37,22,20,10,wait=200); m.keys('B B')
m.keys('S W60 D W30 D W30 D W30 D W30 A W120 .')
for k in 'E . D . D . D . D . A . B . R . E . D . D . B . B .'.split():
    m.keys(k if k=='.' else k+' W60')
m.flush('dn',2)
