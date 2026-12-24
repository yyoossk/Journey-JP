import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba',sav='/tmp/sv5/w.sav')
g.watch(0x2000060,0x2002470)
g.run(400)
for i in range(14): g.press('A'); g.run(60)
g.run(300)
for i in range(10): g.press('B'); g.run(40)
g.press('START'); g.run(60); g.press('UP'); g.run(20); g.press('A'); g.run(200)   # ずかん?
g.shot('/tmp/sv5/w8.png')
g.wlog('/tmp/sv5/w8.txt')
