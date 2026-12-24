"""走っている ときの つれあるきを 2 フレームごとに 写す。python3 t_run_shots.py ROM名"""
from lib import *
import sys
ver = sys.argv[1]
m = M('home', (ver,), 'rs_' + ver)
g = m.G[ver]
m.run(30)
g.hold('b,right'); g.run(30)
fs = []
for i in range(16):
    g.run(2); f = '/tmp/kc/shots/rs_%s_%02d.png' % (ver, i); g.shot(f); fs.append(f)
g.hold('none')
sheet(fs, '/tmp/kc/rs_%s.png' % ver, 8)
