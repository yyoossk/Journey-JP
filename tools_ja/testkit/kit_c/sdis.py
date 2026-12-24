"""イベントスクリプトを 線形に 読む（script_guard の 命令の表）。python3 sdis.py rom 開始(16進) [命令の数]"""
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
import script_guard as S
from charmap import decj
d = open(sys.argv[1], 'rb').read()
a = int(sys.argv[2], 16) & 0x1FFFFFF
n = int(sys.argv[3]) if len(sys.argv) > 3 else 40
SZ = {'B': 1, 'H': 2, 'W': 4, 'P': 4, 'T': 4, 'M': 4, 'S': 4, 'N': 4, 'X': 4}
for _ in range(n):
    op = d[a]
    nm, args = S.OPS.get(op, ('?%02X' % op, ''))
    if args is None:
        print('%07X %s (…)' % (a, nm)); break
    p = a + 1; out = []
    for k in args:
        s = SZ[k]
        v = int.from_bytes(d[p:p + s], 'little'); p += s
        if k == 'T' and 0x8000000 <= v < 0xA000000:
            o = v - 0x8000000; out.append('%X「%s」' % (v, decj(d[o:d.index(b'\xff', o)])[:50]))
        else:
            out.append('%X' % v)
    print('%07X %s %s' % (a, nm, ' '.join(out)))
    a = p
    if nm in ('end', 'return', 'goto'): break
