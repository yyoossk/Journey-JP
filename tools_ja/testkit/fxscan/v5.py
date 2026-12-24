import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/bag.ss')
for k in range(8):
    g.press('RIGHT'); g.run(40); g.shot('sh/p%d.png'%k)
g.close()
