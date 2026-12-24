"""python3 act.py IN OUT 'tokens'  a b u d l r st se L R (押す) wN(待つ) s:名前(撮る) hU20(押しつづけ) pa:名前:N(Aを押して毎回撮る N 回) g:x,y(歩く) e:N/S/E/W w:x,y(入る)"""
import sys
from duo import *
d = Duo(sys.argv[1]); d.tagp = sys.argv[2]
K = dict(a='a', b='b', u='up', d='down', l='left', r='right', st='start', se='select', L='l', R='r')
for t in sys.argv[3].split():
    if t in K: d.press(K[t], 1, 30)
    elif t[0] == 'w' and t[1:].isdigit(): d.run(int(t[1:]))
    elif t.startswith('s:'): d.snap(t[2:])
    elif t.startswith('pa:'):
        _, nm, n = t.split(':')
        for k in range(int(n)): d.press('a', 1, 50); d.snap('%s_%02d' % (nm, k))
    elif t.startswith('pb:'):
        _, nm, n = t.split(':')
        for k in range(int(n)): d.press('b', 1, 50); d.snap('%s_%02d' % (nm, k))
    elif t[0] == 'h':
        for g in d.G: g.hold(dict(U='up', D='down', L='left', R='right')[t[1]]); g.run(int(t[2:])); g.hold('none'); g.run(10)
    elif t.startswith('g:'):
        x, y = map(int, t[2:].split(',')); print(t, d.walkto((x, y), maxsteps=800), d.loc(1), d.pos(1), d.pos(0), flush=True)
    elif t.startswith('e:'): print(t, goedge(d, t[2]), flush=True)
    elif t.startswith('w:'):
        x, y = map(int, t[2:].split(',')); print(t, enter(d, x, y), d.loc(1), d.pos(1), d.pos(0), flush=True)
    elif t == 'settle': d.settle()
    elif t == 'pos': print('pos', d.loc(0), d.pos(0), d.loc(1), d.pos(1), d.ow(0), d.ow(1), flush=True)
    else: print('?', t)
d.save(sys.argv[2])
print('end', d.loc(0), d.pos(0), d.loc(1), d.pos(1), d.ow(0), d.ow(1))
