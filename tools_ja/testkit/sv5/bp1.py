from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/at13.ss')
g.hold(sys.argv[1])
print(g.bp(int(sys.argv[2],16), int(sys.argv[3]), '/tmp/sv5/bp1.txt'))
g.hold('none')
