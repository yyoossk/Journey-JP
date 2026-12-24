from boot import *
import os
if os.path.exists('/tmp/sv5/ngx.sav'): os.remove('/tmp/sv5/ngx.sav')
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav')
for t in range(80):
    for i in range(5): g.press('A'); g.run(30)
    pc=g.pc()
    if pc<0x8000000: 
        print('stuck at t',t,hex(pc)); g.shot('/tmp/sv5/stuck.png'); break
g.save_state('/tmp/sv5/ngdbg.ss')
