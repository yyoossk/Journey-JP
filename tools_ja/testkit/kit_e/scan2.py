import pickle, struct, sys
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
import enums
sp = enums.load('/home/claude/exp115/include/constants/species.h', 'SPECIES_')
d = open('/home/claude/Journey-JP/roms/journey_v104.gba', 'rb').read()
s = pickle.load(open('/tmp/kite_scan.pkl', 'rb'))
ins = sorted(s['ins'])
import bisect
for a in ins:
    op = d[a]
    if op == 0x25 and struct.unpack_from('<H', d, a + 1)[0] == 0x1E1:
        # 前の setvar 0x8004
        k = bisect.bisect_left(ins, a)
        for b in reversed(ins[max(0, k - 12):k]):
            if d[b] == 0x16 and struct.unpack_from('<H', d, b + 1)[0] == 0x8004:
                v = struct.unpack_from('<H', d, b + 3)[0]
                print('special1E1', hex(a), v, sp.get(v)); break
    if op == 0x23 and struct.unpack_from('<I', d, a + 1)[0] == 0x0A22A55D:
        print('createmon', hex(a), d[a+5:a+12].hex(), sp.get(struct.unpack_from('<H', d, a + 7)[0]))
