from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[2].split(','):
    if k: g.press(k); g.run(70)
g.run(60); g.shot(sys.argv[3]); g.save_state(sys.argv[4])
