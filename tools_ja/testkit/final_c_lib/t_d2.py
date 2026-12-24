from f import *
m=M('home',('e5',),'d2')
m.script(b'\x44'+struct.pack('<HH',165,1)); m.run(300); m.keys('.')
m.keys('S W40 .'); m.keys('B W30')
wild(m,18,60); m.run(300); m.keys('.')
m.flush('d2',3)
