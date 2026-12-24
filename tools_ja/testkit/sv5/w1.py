from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/at13.ss')
st=g.r32(0x30054E0)
g.watch(st, st+4)
g.press('RIGHT'); g.run(80)
g.wlog('/tmp/sv5/w1.txt'); print(g.r8(st))
