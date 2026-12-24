import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/party_sub.ss')
g.rwatch('/tmp/bb/rw.txt')
for i in range(4): g.press('down',6,14); g.run(6)
g.press('a',6,30); g.run(120)
g.rlog('/tmp/bb/rl1.txt')
for k in ['right','a']:
    g.press(k,6,20); g.run(40)
g.rlog('/tmp/bb/rl2.txt')
