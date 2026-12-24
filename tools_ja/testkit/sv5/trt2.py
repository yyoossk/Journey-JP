from boot import *
import struct,sys,random
S={l.split()[0]:int(l.split()[1],16) for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/b7.sav'); g.load_state('/tmp/sv5/base7.ss'); g.run(2)
BUF=0x0203F800
sb1=g.r32(0x30054DC)
for i in range(6):
    src=sb1+0x238+100*i
    orig=g.read(src,80,tmp='/tmp/sv5/_o.bin')
    g.call(0x8000000+S['Box21_Pack'], src, BUF)
    g.call(0x8000000+S['Box21_Unpack'], BUF, BUF+0x100)
    back=g.read(BUF+0x100,80,tmp='/tmp/sv5/_b.bin')
    print(i, orig==back, orig[:4].hex(), [k for k in range(80) if orig[k]!=back[k]][:10])
