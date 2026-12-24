from f import *
m=M('camp0',('jp','e5'),'bagram')
for t in m.vers:
    s1=m.sb1(t); d=m.rd(t,s1,0x3DFC)
    for o in range(0,len(d)-4,2):
        it=struct.unpack_from('<H',d,o)[0]
        if it in (959,978,979,980,981,982):
            print(t,hex(o),it,d[o+2:o+4].hex())
t='jp'; s1=m.sb1(t); d=m.rd(t,s1,0x1000)
for o in range(0x300,0xC00,4):
    it,q=struct.unpack_from('<HH',d,o)
    if it: print(hex(o),it,hex(q^0x760D))
