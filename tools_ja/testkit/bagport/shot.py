import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom, ss, out = sys.argv[1:4]
g = GBA(rom); g.load_state(ss); g.run(int(sys.argv[4]) if len(sys.argv) > 4 else 30); g.shot(out); g.close()
