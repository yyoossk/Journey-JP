from boot import *
import sys
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/ng5.sav'); g.load_state(sys.argv[1])
for k in sys.argv[2].split(','):
    if ':' in k: k,n=k.split(':'); n=int(n)
    else: n=1
    for _ in range(n): g.press(k); g.run(30)
g.shot('/tmp/sv5/ngl.png'); g.save_state(sys.argv[3]); g.close()
