import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom, st, pre, n, out = sys.argv[1], sys.argv[2], sys.argv[3].split(), int(sys.argv[4]), sys.argv[5]
g=GBA(rom); g.load_state(st); g.hold('none')
for s in pre:
    if s.startswith('W'): g.run(int(s[1:]))
    else: g.press(s,6,20); g.run(20)
for i in range(n):
    g.run(8); g.shot('%s_%03d.png'%(out,i))
g.close()
