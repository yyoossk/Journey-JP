import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
v=sys.argv[1]; g=G(v,'intro2'); g.run(30)
for i in range(6): g.pk('b',1,20)
g.pk('start',1,40); g.pk('a',1,60)
for i in range(40):
    g.pk('a',1,70); g.sh('cs3_%02d'%i)
g.st('intro3')
print(v,hex(g.r32(0x3006a1c)))
