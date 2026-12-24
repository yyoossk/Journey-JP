from boot import *
import sys
rom=sys.argv[5] if len(sys.argv)>5 else '/home/claude/Journey-JP/roms/journey_v105.gba'
g=GBA(rom,sav='/tmp/sv5/ng5.sav'); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[3].split(','):
    if not k: continue
    n=1
    if ':' in k: k,n=k.split(':'); n=int(n)
    for _ in range(n): g.press(k,8,16); g.run(10)
g.run(40); g.shot(sys.argv[4]); g.save_state(sys.argv[2])
