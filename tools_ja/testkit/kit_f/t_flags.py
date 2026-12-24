from k import *
import sys
res = {}
for st in sys.argv[1:]:
    m = M(st, ('base',), 'fl')
    sb1 = m.sb1('base')
    res[st] = m.rd('base', sb1 + 0x1270, 0x120)
    m.close()
a, b = res[sys.argv[1]], res[sys.argv[2]]
for i in range(len(a)):
    x = a[i] ^ b[i]
    for k in range(8):
        if x >> k & 1: print('flag %X : %d -> %d' % (8 * i + k, a[i] >> k & 1, b[i] >> k & 1))
