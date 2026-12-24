from boot import *
import sys
rom=sys.argv[1]; out=sys.argv[2]
import os
if os.path.exists('/tmp/sv5/ngx.sav'): os.remove('/tmp/sv5/ngx.sav')
g=GBA(rom,sav='/tmp/sv5/ngx.sav')
for t in range(60):
    for i in range(5): g.press('A'); g.run(30)
for k in ['R']*6: g.press(k); g.run(40)
for t in range(7):
    for i in range(5): g.press('A'); g.run(30)
g.press('LEFT'); g.run(30)
for i in range(4): g.press('DOWN'); g.run(30)
g.press('A'); g.run(30)
for t in range(150):
    for i in range(5): g.press('A'); g.run(30)
g.shot(out+'.png'); g.save_state(out)
print(hex(g.r32(0x30054DC)), hex(g.r32(0x30054E0)), hex(g.r32(0x3006A18+4)))
