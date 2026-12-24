from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state(sys.argv[1]); g.run(5)
g.call(0x82617c1, int(sys.argv[3]))
g.run(200); g.shot('/tmp/sv5/pcui.png'); g.save_state(sys.argv[2]); print(hex(g.r32(0x3006A1C)))
