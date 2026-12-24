import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom, sav, out = sys.argv[1], sys.argv[2], sys.argv[3]
g=GBA(rom, sav)
g.run(400)
for i in range(6):
    g.press('a',6,30); g.run(90)
g.run(200)
g.shot(out+'.png')
g.save_state(out+'.ss')
