import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'intro40'); g.run(30)
g.pk('right',{'jp':3,'en':2}[v],30)
for r in range(3):
    g.pk('down',1,30); g.sh('csd%d'%r)
    g.pk('right',1,30); g.sh('csd%dr'%r)
g.pk('down',1,30); g.sh('csd3')
g.pk('a',1,60); g.sh('csc')
for i in range(45):
    g.pk('a',1,70); g.sh('cso%02d'%i)
g.st('intro2')
print(v,hex(g.r32(0x3006a1c)))
