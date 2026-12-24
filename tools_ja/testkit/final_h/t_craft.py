from f import *
m=M('craft2a',('jp','e5'),'cr'); reenter(m)
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
m.keys('A W60 A W60 A W60 A W90')
m.keys('D W30 A W90 .')
for cat in range(12):
    for i in range(16): m.keys('D W25 .')
    m.keys('R W40 .')
    m.flush('cr_%02d'%cat,cols=4)
