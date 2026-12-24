import sys; sys.path.insert(0,'/tmp/play104_a')
import nv; nv.ROMS['jp']='/tmp/jp104_b.gba'
st=sys.argv[1]; ks=map(int,sys.argv[2:])
for k in ks:
    g=nv.open_g('jp',st); m0=nv.mapid(g)
    wx,wy=nv.events(g)[1][k]
    nv.goto(g,(wx,wy)); g.run(120)
    if nv.mapid(g)==m0:
        for d in ('up','down','left','right'):
            g.hold(d); g.run(20); g.hold('none'); g.run(120)
            if nv.mapid(g)!=m0: break
    g.run(60)
    f='/tmp/play104_a/d/sh/_w_%s_%d.png'%(st,k); g.shot(f)
    print(k,(wx,wy),hex(nv.mapid(g)[0]),len(nv.events(g)[0]),f); g.close()
