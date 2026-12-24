from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/at13.ss')
p=g.r32(0x203c2ec); print(hex(p))
g.watch(p+0x214, p+0x21c)
g.press(sys.argv[1]); g.run(80)
g.wlog('/tmp/sv5/w2.txt')
