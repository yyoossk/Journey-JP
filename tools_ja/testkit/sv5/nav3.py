from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('pcui.ss'); g.run(5)
st=g.r32(0x30054E0)
g.press('R',8,4)
for t in range(10):
    g.run(30); print(t,g.r8(st))
g.shot('/tmp/sv5/r9.png')
