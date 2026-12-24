import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/home/claude/Journey-JP/roms/journey.gba'); g.load_state('/tmp/jpb/a_two.ss')
for i in range(3):
    g.press('A'); g.run(90)
g.shot('/tmp/jpb/w2a.png')
g.watch(0x2020000,0x2040000)
g.press('A'); g.run(30)
g.wlog('/tmp/jpb/w2.txt'); g.shot('/tmp/jpb/w2b.png')
