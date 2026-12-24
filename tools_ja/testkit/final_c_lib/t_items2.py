from f import *
m=M('home',('jp','e4','e5'),'items2')
for it in (162,700):
    m.script(b'\x44'+struct.pack('<HH',it,1)); m.keys('W30 .'); m.keys('B B W30')
m.flush('items2',1)
