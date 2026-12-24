from boot import *
import struct
g=GBA('/home/claude/Journey-JP/roms/journey_v105.gba',sav='/tmp/sv5/p5.sav'); g.load_state('/tmp/sv5/a2.ss')
st=0x202d968
for o in range(0,0xA9D0,4): g.w32(st+o,0xA5000000|o)
g.press('START'); g.run(60)
g.press('UP'); g.run(20); g.press('UP'); g.run(20); g.shot('/tmp/sv5/m2.png')
g.press('A'); g.run(90); g.shot('/tmp/sv5/m3.png')
g.press('A'); g.run(400); g.shot('/tmp/sv5/m4.png')
g.press('A'); g.run(400); g.shot('/tmp/sv5/m5.png')
g.close()
