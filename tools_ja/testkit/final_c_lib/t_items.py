from f import *
m=M('home',('jp','e5','e4'),'items')
for it in (165,167,173,176,178,703,704,772,305):
    m.additem(it,1)
m.keys('B B W30')
m.save('home2')
m.keys('S W30 D D A W90 .')
for i in range(3): m.keys('R W40 .')
for i in range(3): m.keys('L W40 .')
m.flush('items1')
