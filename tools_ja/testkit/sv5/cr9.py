from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pcw.ss')
for f in range(40):
    g.run(1)
    print(f, hex(g.pc()), hex(int(g.cmd('reg',13),16)), hex(g.r32(0x3006A1C)))
