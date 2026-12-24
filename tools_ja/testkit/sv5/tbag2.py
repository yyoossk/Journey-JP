from boot import *
import sys
g=GBA('/tmp/sv5/my.gba',sav='/tmp/sv5/bag.sav'); g.load_state('/tmp/sv5/bagtest.ss'); g.run(5)
for k in range(int(sys.argv[1])): g.press('LEFT'); g.run(60)
g.shot('/tmp/sv5/c0.png')
for n,tag in ((60,1),(60,2),(60,3),(40,4),(1,5)):
    for i in range(n): g.press('DOWN')
    g.run(30); g.shot('/tmp/sv5/c%d.png'%tag)
g.save_state('/tmp/sv5/bagtest2.ss')
