import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/jpb/%s_two.ss'%sys.argv[2])
# go back: we saved after 2 presses (2nd msg shown). press A to next (first msg again?) and log writes
g.watch(0x2003EB8,0x2003EBC)
for i in range(4):
    g.press('A'); g.run(90)
g.wlog('/tmp/jpb/w.txt'); g.shot('/tmp/jpb/w.png')
