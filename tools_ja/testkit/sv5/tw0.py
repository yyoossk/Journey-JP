import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state(sys.argv[1]); g.run(2)
g.watch(0x2000060,0x2002470)
for i in range(int(sys.argv[2])): g.press('A'); g.run(40)
g.wlog('/tmp/sv5/w7.txt'); g.shot('/tmp/sv5/w7.png')
