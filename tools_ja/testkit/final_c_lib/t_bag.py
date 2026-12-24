from f import *
m=M('home',('jp','e5'),'bag')
m.warp(46,4,12,4); m.keys('B')
for it in (162,173,175,164): m.additem(it,1)
m.keys('B B W30 S W30 .')
m.keys('D W10 . A W90 .')
for i in range(5): m.keys('R W40 .')
m.flush('bag1')
