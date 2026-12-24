import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(1)
p1=g.r32(0x30054dc)
off=int(sys.argv[4],16); n=int(sys.argv[5],16)
for i in range(n): g.w8(p1+off+i,0xff)
g.press('a',6,20); g.run(150); g.shot(sys.argv[3])
