from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n5.ss')
prev=None
for t in range(220):
    g.press('START' if t%7==6 else 'A'); g.run(26)
    cb=g.r32(0x3006A18+4)
    if cb!=prev: print(t,hex(cb)); prev=cb; g.save_state('/tmp/sv5/trs%d.ss'%t); g.shot('/tmp/sv5/trs%d.png'%t)
