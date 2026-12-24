"""両方の版で同じ目的地へ歩く
python3 go.py IN OUT goal [goal2 ...]
goal: N S E W / x,y / wK（K 番のワープに入る）/ seq:<d.py の入力>（両方に同じ入力）
"""
import sys
sys.path.insert(0, '/tmp/play104_a')
import nv; nv.ROMS['jp']='/tmp/jp104_b.gba'
import nv
from PIL import Image
_lo=nv.live_objs
nv.live_objs=lambda g: [o for o in _lo(g) if o[0]<250]

inp, out = sys.argv[1], sys.argv[2]
goals = sys.argv[3:]
ims = []
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
for v in ('en', 'jp'):
    g = nv.open_g(v, inp)
    for gl in goals:
        if gl.startswith('w'):
            k = int(gl[1:])
            wx, wy = nv.events(g)[1][k]
            m0 = nv.mapid(g)
            ok = nv.goto(g, (wx, wy))
            g.run(120)
            if nv.mapid(g) == m0:
                # ドアの前で上・下を押す
                for d in ('up', 'down', 'left', 'right'):
                    g.hold(d); g.run(20); g.hold('none'); g.run(120)
                    if nv.mapid(g) != m0: break
            print(v, gl, 'map', hex(nv.mapid(g)[0]), nv.pos(g))
        elif gl.startswith('seq:'):
            for s in gl[4:].split():
                k = s[0]
                n = s[1:]
                if k in M:
                    g.hold(M[k]); g.run(int(n or 16)); g.hold('none'); g.run(8)
                elif k == 'W': g.run(int(n))
                elif k == 'A': g.press('a', 6, 20); g.run(20)
                elif k == 'B': g.press('b', 6, 20); g.run(20)
        else:
            if ',' in gl: gl2 = tuple(map(int, gl.split(',')))
            else: gl2 = gl
            ok = nv.goto(g, gl2)
            print(v, gl, ok, nv.pos(g), hex(nv.mapid(g)[0]), 'mapsec', hex(nv.mapid(g)[1]))
    g.run(30)
    f = '/tmp/play104_a/d/sh/_go_%s.png' % v
    g.shot(f); ims.append(f)
    nv.save(g, out)
    g.close()
im = Image.new('RGB', (484, 160))
im.paste(Image.open(ims[0]), (0, 0)); im.paste(Image.open(ims[1]), (244, 0))
im.save('/tmp/play104_a/d/sh/go_%s.png' % out)
