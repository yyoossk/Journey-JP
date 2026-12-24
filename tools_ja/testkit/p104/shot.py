import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom, st, out = sys.argv[1], sys.argv[2], sys.argv[3]
seq = sys.argv[4].split() if len(sys.argv) > 4 else []
g = GBA(rom); g.load_state(st); g.run(30)
for k in seq:
    if k.startswith('W'): g.run(int(k[1:]))
    else: g.press(k, 6, 20); g.run(30)
g.shot(out)
print(hex(g.pc()))
g.close()
