import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
for k in sys.argv[4:]:
    if k.startswith('w'): g.run(int(k[1:])); continue
    g.press(k,6,20); g.run(30)
g.run(60)
g.shot(sys.argv[3]+'.png'); g.save_state(sys.argv[3]+'.ss')
