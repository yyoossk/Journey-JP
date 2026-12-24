"""python3 sweep.py IN NAME OUT [skip-objs-k,..]"""
import sys
from duo import *
inp, name, outst = sys.argv[1:4]
skip = set(int(x) for x in sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[4] else set()
d = Duo(inp)
objs, bgs, warps = events(d)
live = live_objs(d)
res = []
for o in objs:
    if o['k'] in skip or not o['scr'] or o['lid'] not in live: continue
    live = live_objs(d)
    if o['lid'] not in live: continue
    x, y = live[o['lid']]
    ok = approach(d, x, y)
    if not ok: print('unreachable obj', o['k'], (x, y)); continue
    r = talk_until_free(d, '%s_o%02d' % (name, o['k']))
    d.settle()
    res.append(('o%02d' % o['k'], (x, y), r))
    print('obj', o['k'], (x, y), len(r), flush=True)
for k, b in enumerate(bgs):
    if b['kind'] > 4: continue
    ok = approach(d, b['x'], b['y'], 'up')
    if not ok: print('unreachable sign', k, (b['x'], b['y'])); continue
    r = talk_until_free(d, '%s_s%02d' % (name, k))
    res.append(('s%02d' % k, (b['x'], b['y']), r))
    print('sign', k, (b['x'], b['y']), len(r), flush=True)
d.save(outst)
pairs = [p for _, _, r in res for p in r]
for i in range(0, len(pairs), 16):
    sheet(pairs[i:i + 16], D + 'sheets/%s_%02d.png' % (name, i // 16))
for tag, out in getattr(d, 'battles', []):
    print('battle', tag, len(out))
print('pages', (len(pairs) + 15) // 16)
