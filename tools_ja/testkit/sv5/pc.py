from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state(sys.argv[1]); g.run(5)
g.call(int(sys.argv[3],16))
g.run(300); g.shot('/tmp/sv5/pc0.png'); g.save_state(sys.argv[2])
