from f import *
m=M('bt1',('jp','e5'),'bt2')
m.keys('B W30 B W30 B W60 .')
m.keys('A W60 .')
m.keys('S W30 .')
m.keys('A W200 .')
for i in range(10): m.keys('W80 .')
m.save('bt2')
m.flush('bt2',2)
