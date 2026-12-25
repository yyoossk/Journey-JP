import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_SCR}/play104_a')
import nv; nv.ROMS['jp']=f'{JJP_SCR}/jp104_b.gba'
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
    f=f'{JJP_SCR}/play104_a/d/sh/_w_%s_%d.png'%(st,k); g.shot(f)
    print(k,(wx,wy),hex(nv.mapid(g)[0]),len(nv.events(g)[0]),f); g.close()
