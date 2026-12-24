import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,st,out=sys.argv[1],sys.argv[2],sys.argv[3]
keys=sys.argv[4:]
g=GBA(rom); g.load_state(st); g.run(30)
for i,k in enumerate(keys):
    if k.startswith('w'): g.run(int(k[1:])); continue
    g.press(k); g.run(20)
g.shot(out); g.close()
