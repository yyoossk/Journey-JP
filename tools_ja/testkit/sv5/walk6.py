from boot import *
import sys
rom=sys.argv[4]
g=GBA(rom,sav='/tmp/sv5/ng5.sav'); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[2].split(','):
    k,n=k.split(':'); g.hold(k); g.run(int(n)); g.hold('none'); g.run(10)
g.run(30); g.shot(sys.argv[3]); g.save_state(sys.argv[3].replace('.png','.ss'))
