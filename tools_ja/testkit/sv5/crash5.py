from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/trs35.ss')
for f in range(300):
    g.save_state('/tmp/sv5/pre5.ss')
    g.run(1)
    cb=g.r32(0x3006A18+4)
    if cb!=0x81c9049: print('frame',f,hex(cb)); break
