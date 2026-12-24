import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fixw/wj.ss'); g.run(10)
g.press('START'); g.run(40); g.shot('sh/m0.png')
g.save_state('/tmp/fxscan/menu.ss')
g.close()
