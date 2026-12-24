import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(int(sys.argv[4]) if len(sys.argv)>4 else 2); g.shot(sys.argv[3])
