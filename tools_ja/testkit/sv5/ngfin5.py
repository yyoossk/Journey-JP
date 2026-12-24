from boot import *
import sys
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/ng5.sav'); g.load_state(sys.argv[1])
for t in range(int(sys.argv[3])):
    for i in range(5): g.press('A'); g.run(30)
    if t%40==39: g.shot('/tmp/sv5/nf%d.png'%t)
g.save_state(sys.argv[2]); g.shot('/tmp/sv5/nfend.png')
print(hex(g.r32(0x3006A18+4)))
