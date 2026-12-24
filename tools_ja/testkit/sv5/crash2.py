from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pre_t.ss')
g.hold('START')
for f in range(16):
    if f==4: g.hold('none')
    g.save_state('/tmp/sv5/pre_ff.ss')
    g.run(1)
    cb=g.r32(0x3006A18+4)
    print(f,hex(cb),hex(g.pc()))
    if cb==0x81c9049: break
