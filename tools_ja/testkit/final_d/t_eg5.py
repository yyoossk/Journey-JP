from f import *
m=M('eg3',('jp',),'eg5')
t='jp'; s1=m.sb1(t); buf=m.rd(t,s1,0x3DFC)
for o in range(0x3120,0x3170,4): print(hex(o),buf[o:o+4].hex())
