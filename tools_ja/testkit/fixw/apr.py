import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_SCR}/play104_a')
import nv
nv.ROMS['jp']=f'{JJP_SCR}/fixw/cur.gba'
st=sys.argv[1]
for v in ('jp','en'):
    for k,(x,y) in enumerate(((16,13),(18,13))):
        g=nv.open_g(v,st); w,h,M=nv.layout(g)
        ok=nv.face_talk(g,x,y,w,h,M); g.run(40); print(v,k,ok)
        for j in range(5):
            g.shot(f'{JJP_SCR}/fixw/apr/%s_%d_%d.png'%(v,k,j)); g.press('a',6,20); g.run(40)
        g.close()
