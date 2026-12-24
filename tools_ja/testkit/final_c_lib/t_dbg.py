from f import *
m=M('home',('e5',),'dbg')
m.warp(46,4,12,4); m.keys('B .')
m.script(b'\x44'+struct.pack('<HH',162,1)); m.keys('W30 .')
m.keys('B . B . S W30 .')
print(hex(m.cb2('e5')))
m.flush('dbg',3)
