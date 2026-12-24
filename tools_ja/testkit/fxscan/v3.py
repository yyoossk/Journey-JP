import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
for k in range(5):
    g.press('UP'); g.run(20); g.shot('sh/u%d.png'%k)
g.close()
