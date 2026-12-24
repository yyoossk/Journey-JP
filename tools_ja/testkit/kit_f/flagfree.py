import sys, struct, pickle
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from fr_align import maps
used = set()
for pk in ('/tmp/kitf/v105.pkl', '/tmp/kitf/jp.pkl'):
    f, v = pickle.load(open(pk, 'rb')); used |= set(f)
for rom in ('/home/claude/Journey-JP/roms/journey_v105.gba', '/tmp/kitf/base.gba'):
    d = open(rom, 'rb').read()
    for h in maps(d):
        ev = struct.unpack_from('<I', d, h + 4)[0] - 0x08000000
        no = d[ev]; op = struct.unpack_from('<I', d, ev + 4)[0] - 0x08000000
        for k in range(no):
            used.add(struct.unpack_from('<H', d, op + 24 * k + 20)[0])
print('object flags+scripts', len(used))
free = [f for f in range(0x900) if f not in used and not (0x500 <= f <= 0x7A1)]
runs = []; s = None
for f in range(0x901):
    if f in free and s is None: s = f
    if f not in free and s is not None: runs.append((s, f - 1)); s = None
for a, b in runs:
    if b - a >= 7: print('%X-%X (%d)' % (a, b, b - a + 1))
