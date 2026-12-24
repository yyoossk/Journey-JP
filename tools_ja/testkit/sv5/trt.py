from boot import *
import struct,sys
g=GBA('/tmp/sv5/t21.gba',sav='/tmp/sv5/b7.sav'); g.load_state('/tmp/sv5/base7.ss'); g.run(2)
BUF=0x0203F800
sb1=g.r32(0x30054DC)
bad=0
for i in range(6):
    src=sb1+0x238+100*i
    orig=g.read(src,80,tmp='/tmp/sv5/_o.bin')
    g.call(0x9FF8001, src, BUF)          # pack
    g.call(0x9FF8155, BUF, BUF+0x100)    # unpack
    back=g.read(BUF+0x100,80,tmp='/tmp/sv5/_b.bin')
    print(i, orig==back, orig[:4].hex(), [k for k in range(80) if orig[k]!=back[k]][:10])
