from boot import *
import os,sys
rom=sys.argv[1]
if os.path.exists('/tmp/sv5/nbx.sav'): os.remove('/tmp/sv5/ngx.sav')
g=GBA(rom,sav='/tmp/sv5/nbx.sav')
def A(n):
    for t in range(n):
        for i in range(5): g.press('A'); g.run(30)
A(60); g.shot('/tmp/sv5/nb/n1.png')
for k in ['R']*6: g.press(k); g.run(40)
g.shot('/tmp/sv5/nb/n2.png')
A(120); g.shot('/tmp/sv5/nb/n3.png'); g.save_state('/tmp/sv5/nb/n3.ss')
