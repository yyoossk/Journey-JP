import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(1)
p1=g.r32(0x30054dc)
OFF=int(sys.argv[5],16) if False else None

pre=sys.argv[3]
for k in sys.argv[4:]:
    if k.startswith('w'): g.run(int(k[1:])); continue
    if k.startswith('s:'): g.shot(pre+k[2:]+'.png'); continue
    if k.startswith('ss:'): g.save_state(pre+k[3:]+'.ss'); continue
    g.press(k,6,20); g.run(40)
