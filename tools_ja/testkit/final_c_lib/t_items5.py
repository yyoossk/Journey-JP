from f import *
m=M('home',('e5',),'items5')
for it in (703,305,165,176):
    m.script(b'\x44'+struct.pack('<HH',it,1)); m.run(400); m.keys('S W40 . B W40')
m.save('home2')
m.flush('items5',4)
