from f import *
import sys
m=M('home2',('jp','e5'),'bt1')
team=[(150,[540,396,58,105],305),(0x458,[57,94,58,19],0),(384,[620,245,89,349],0)]
setteam(m,team)
m.keys('W60')
wild(m,18,60)
m.run(400)
for i in range(4): m.keys('W40 .')
m.keys('A W40 .')     # fight
m.keys('S W30 . Rb W30 . E W30 .')
m.save('bt1')
m.flush('bt1',2)
