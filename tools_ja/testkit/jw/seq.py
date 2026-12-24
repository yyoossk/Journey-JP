import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
# python3 seq.py rom state prefix  key... ; 'sN' = screenshot name N, 'wN' wait
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
pre=sys.argv[3]
for k in sys.argv[4:]:
    if k.startswith('w'): g.run(int(k[1:])); continue
    if k.startswith('s:'): g.shot(pre+k[2:]+'.png'); continue
    if k.startswith('ss:'): g.save_state(pre+k[3:]+'.ss'); continue
    g.press(k,6,20); g.run(40)
