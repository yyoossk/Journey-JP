import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
g=G('e4','ng4'); g.keys('U*4 L L D*4 A',30); g.run(60)
for i in range(400):
    c=g.r32(0x3006a1c)
    if c==0x81c8ddd and i>50: break
    g.pk('a',1,40)
    if i%15==14: g.pk('start',1,30)
print(i,hex(g.r32(0x3006a1c))); g.run(300); g.sh('ng7'); g.st('ng7')
