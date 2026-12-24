from boot import *
import sys
from lib4 import *
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state('/tmp/sv5/j1.ss'); g.run(5)
sb1=g.r32(SB1P); g.w32(sb1+0x1A90,0x58455449)
for i in range(180): setslot(g,'items',i,1+i,1+i%99)
g.watch(0x2000000,0x2040000)
g.press('START'); g.run(60)
g.press('DOWN'); g.run(20); g.press('DOWN'); g.run(20)
g.press('A'); g.run(120)
g.wlog('/tmp/sv5/w2.txt')
g.close()
