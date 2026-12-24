"""python3 go.py IN OUT 'S S E x,y ...'   N/S/E/W = マップのはしへ、x,y = その座標へ、w:x,y = そこへ行ってワープ"""
import sys
from duo import *
d = Duo(sys.argv[1]); d.tagp = sys.argv[2]
for t in sys.argv[3].split():
    if t in 'NSEW':
        print(t, goedge(d, t), flush=True)
    elif t.startswith('w:'):
        x, y = map(int, t[2:].split(','))
        print(t, enter(d, x, y), d.loc(1), d.pos(1), d.pos(0), flush=True)
    elif t[0] in 'UDLR' and t[1:].isdigit():
        for g in d.G: g.hold(dict(U='up',D='down',L='left',R='right')[t[0]]); g.run(int(t[1:])); g.hold('none'); g.run(10)
        d.settle()
    else:
        x, y = map(int, t.split(','))
        print(t, d.walkto((x, y), maxsteps=800), d.loc(1), d.pos(1), d.pos(0), flush=True)
d.snap('go_' + sys.argv[2]); d.save(sys.argv[2])
for tag, out in getattr(d, 'battles', []): print('battle', tag, len(out))
