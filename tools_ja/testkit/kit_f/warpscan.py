import sys, struct, collections
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
import script_guard as SG
d = open(sys.argv[1], 'rb').read()
w = SG.walker(d)
grp = set(int(x) for x in sys.argv[2].split(','))
for a in sorted(w.ins):
    op = d[a]
    if op in (0x39, 0x3A, 0x3B, 0x3D, 0x3E, 0x3F, 0xC4, 0xD1, 0xE0, 0xD7):
        g, m = d[a + 1], d[a + 2]
        if g in grp: print('%07X %02X grp %d map %d root %X' % (a, op, g, m, w.block_root.get(a, 0)))
