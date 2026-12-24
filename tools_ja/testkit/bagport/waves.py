import pickle, sys
from h import *
def waves(d):
    W = {}
    L = len(d)
    import numpy as np
    a = np.frombuffer(d, dtype=np.uint32)
    for i in range(0, len(a) - 3, 1):
        p = i * 4
        t = d[p]
        if t not in (0x00, 0x08, 0x10, 0x18): continue
        w = int(a[i + 1])
        if not (0x08000000 <= w < 0x08000000 + L): continue
        o = w - 0x08000000
        if o % 4 or o + 16 > L: continue
        if d[o] or d[o+1] or d[o+2] or d[o+3] not in (0, 0x40): continue
        size = struct.unpack_from('<I', d, o + 12)[0]
        freq = struct.unpack_from('<I', d, o + 4)[0]
        if not (0 < size < 0x200000) or not (1000 < freq < 0x10000000): continue
        if o in W: W[o][1].append(p)
        else: W[o] = (size, [p])
    return W
if __name__ == '__main__':
    for nm, d in (('O', O), ('N', N)):
        W = waves(d)
        pickle.dump(W, open('/tmp/bagport/waves%s.pkl' % nm, 'wb'))
        print(nm, len(W), sum(v[0] for v in W.values()))
