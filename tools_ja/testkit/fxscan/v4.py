import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
for k in range(4): g.press('UP'); g.run(10)
g.press('A'); g.run(120); g.shot('sh/b0.png')
g.save_state('/tmp/fxscan/bag.ss')
g.close()
