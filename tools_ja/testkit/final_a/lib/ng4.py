import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
g=G('e4'); g.run(600)
for i in range(4): g.pk('a',1,60)
for i in range(6): g.pk('r',1,40)
for i in range(3): g.pk('a',1,60)
# intro: A spam, but char select needs down to confirm; we'll spam A/B/start combos
for i in range(300):
    g.pk('a',1,40)
    if i%20==19:
        g.pk('down',4,20); g.pk('start',1,30)
    if g.r32(0x3006a1c)==0x81c8ddd and i>100: break
print(i,hex(g.r32(0x3006a1c))); g.run(300); g.sh('ng4'); g.st('ng4')
