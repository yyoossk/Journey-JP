from f import *
m=M('camp0',('jp','e5'),'craft2')
m.run(1500)
m.script(b''.join(b'\x44'+struct.pack('<HH',it,q) for it,q in ((520,20),(35,10),(516,5))))
m.run(1500); m.keys('B B B B W60')
# fill items pocket
for t,g in m.G.items():
    s1=m.sb1(t); key=g.r16(m.sb2(t)+0xF20)
    # find the key from potion slot: assume potion slot0 has qty1
    q0=g.r16(s1+0x49A); it0=g.r16(s1+0x498)
    print(t,'slot0',it0,hex(q0), 'key?',hex(key))
m.save('craft2a')
for t,g in m.G.items(): g.press('up',3,10); g.run(20)
m.keys('A W60 A W60 A W60 A W90')
m.keys('D W30 A W90 .')
for k in 'A A A A A A'.split(): m.keys(k+' W60 .')
m.flush('craft2',cols=2)
