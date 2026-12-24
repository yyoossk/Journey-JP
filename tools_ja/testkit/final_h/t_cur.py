from f import *
m=M('bag0',('jp','e5'),'cur'); reenter(m)
m.run(300)
m.keys('S W60 D W30 D W30 A W150 .')
for i in range(8): m.keys('R W40 .')
m.keys('D W30 . A W40 . A W60 . A W60 . A W60 . A W60 . A W60 . B W60 .')
m.flush('cur',2)
