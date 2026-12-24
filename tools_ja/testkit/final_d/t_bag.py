from f import *
m=M('home',('jp','e5'),'bag')
m.script(b''.join(b'\x44'+struct.pack('<HH',it,3) for it in (114,115,116,117,118,119,960,961,969,970,971,972,973,974,975,976,977)))
m.run(3000); m.keys('B B B B W60')
m.save('bag0')
m.keys('S W60 D W30 D W30 A W120 .')
for p in range(10):
    for i in range(8): m.keys('D W25 .')
    m.keys('R W40 .')
m.flush('bagx',2)
