import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(30); g.shot('s/t5.png')
print(hex(g.r8(0x0200A7A8)), hex(g.r8(0x0200A7A8+4)))
