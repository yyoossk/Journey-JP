"""走っている ときの つれあるきを 2 フレームごとに 写す。python3 t_run_shots.py ROM名"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
ver = sys.argv[1]
m = M('home', (ver,), 'rs_' + ver)
g = m.G[ver]
m.run(30)
g.hold('b,right'); g.run(30)
fs = []
for i in range(16):
    g.run(2); f = f'{JJP_SCR}/kc/shots/rs_%s_%02d.png' % (ver, i); g.shot(f); fs.append(f)
g.hold('none')
sheet(fs, f'{JJP_SCR}/kc/rs_%s.png' % ver, 8)
