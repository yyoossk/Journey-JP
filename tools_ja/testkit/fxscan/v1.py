import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
for i,ss in enumerate(sys.argv[1:]):
    g.load_state(ss); g.run(30); g.shot('/tmp/fxscan/sh/s%d.png'%i)
g.close()
