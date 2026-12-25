import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'menu0'); g.run(30)
for it in range(13):
    for k in range(8):
        g.pk('right',1,20); g.sh('cy0_%02d_%d'%(it,k))
    g.pk('down',1,20)
g.pk('r',1,40); g.pk('r',1,40); g.pk('r',1,40); g.pk('r',1,40)
g.run(30)
for it in range(13):
    for k in range(3):
        g.pk('right',1,20); g.sh('cy4_%02d_%d'%(it,k))
    g.pk('down',1,20)
