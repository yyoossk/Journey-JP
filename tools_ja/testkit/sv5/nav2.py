from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('pcui.ss'); g.run(5)
st=g.r32(0x30054E0)
g.press('R',8,4)
for t in range(8):
    g.run(10); g.shot('/tmp/sv5/r%d.png'%t); print(t,g.r8(st), hex(g.r32(0x3006A1C)))
