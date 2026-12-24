"""built ROM と英語版をくらべ、ポインタの形の 4 バイトが変わった所を分類する"""
import sys, struct, pickle, bisect, collections
import numpy as np
sys.path.insert(0, '/tmp/bagport'); sys.path.insert(0, '/home/claude/Journey-JP/tools_ja')
from h import N, dec, s
J = open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/bagport/jp.gba', 'rb').read()
from romscan import starts_text
a = np.frombuffer(N, dtype=np.uint8); b = np.frombuffer(J, dtype=np.uint8)
n = len(a) - 3
def words(x):
    return (x[:n].astype(np.uint32) | (x[1:n+1].astype(np.uint32) << 8) | (x[2:n+2].astype(np.uint32) << 16) | (x[3:n+3].astype(np.uint32) << 24))
va, vb = words(a), words(b)
m = (va >= 0x08000000) & (va < 0x0A000000) & (va != vb)
pos = np.nonzero(m)[0]
print('changed pointer-shaped windows', len(pos))
WN = pickle.load(open('/tmp/bagport/wavesN_good.pkl', 'rb'))
iv = sorted((o + 16, o + 16 + v[0]) for o, v in WN.items()); st = [x for x, y in iv]
def in_wave(p):
    i = bisect.bisect_right(st, p) - 1
    return i >= 0 and iv[i][0] <= p < iv[i][1]
cls = collections.defaultdict(list)
for p in pos.tolist():
    t = int(va[p]) - 0x08000000
    if in_wave(p):
        cls['wave'].append(p); continue
    if not starts_text(N, t) and p % 4:
        cls['unaligned_nontext'].append(p); continue
    if p % 4 == 0 and p < 0x2DD508:
        cls['code_or_rodata'].append(p); continue
    cls['other'].append(p)
for k, v in cls.items():
    print(k, len(v))
for p in cls['wave']:
    print('wave %X %08X %r' % (p, va[p], s(N, int(va[p]) - 0x08000000)))
for p in cls['unaligned_nontext'][:80]:
    t = int(va[p]) - 0x08000000
    print('unal %X %08X->%08X prev %02X %r ctx %s' % (p, va[p], vb[p], N[t-1], (s(N, t) or '')[:30], N[p-6:p+10].hex()))
pickle.dump(dict(cls), open('/tmp/bagport/audit_cls.pkl', 'wb'))
