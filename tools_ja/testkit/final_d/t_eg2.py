from f import *
m=M('eg1',('jp','e5'),'eg2')
m.keys('A W90 A W60 A W70 . A W70 . A W70 . B W60 B W60')
m.save('eg2')
for t,g in m.G.items():
    s1=m.sb1(t); buf=m.rd(t,s1,0x3DFC)
    for pid in (0x190000,0x320000): print(t,hex(pid),hex(buf.find(struct.pack('<I',pid))))
m.flush('eg2',2)
