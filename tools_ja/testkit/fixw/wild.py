import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom, st, out = sys.argv[1], sys.argv[2], sys.argv[3]
g=GBA(rom); g.load_state(st); g.hold('none')
cb0=g.r32(0x3006A1C)
for i in range(200):
    for d in ('left','right'):
        g.hold(d); g.run(16); g.hold('none'); g.run(2)
        if g.r32(0x3006A1C)!=cb0: break
    if g.r32(0x3006A1C)!=cb0: break
print(i, hex(cb0), hex(g.r32(0x3006A1C)))
g.run(600); g.shot(out+'.png'); g.save_state(out+'.ss')
g.close()
