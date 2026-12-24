import sys
sys.path.insert(0, '/tmp/play104_a')
import nv; nv.ROMS['jp']='/tmp/jp104_b.gba'
_lo=nv.live_objs
nv.live_objs=lambda g: [o for o in _lo(g) if o[0]<250]
inp, out, x, y = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
for v in ('en', 'jp'):
    g = nv.open_g(v, inp)
    w, h, M = nv.layout(g)
    ok = nv.face_talk(g, x, y, w, h, M)
    g.run(30)
    print(v, ok, nv.pos(g))
    nv.save(g, out); g.close()
