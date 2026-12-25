import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *; from team import *
v=sys.argv[1]; st={'e4':'ng8','jp':'intro3'}[v]
d=team_bytes(); g=G(v,st); give(g,0x2036130,0x203611c,d); g.run(900)
for i in range(1,12): run_script(g,b'\x44'+struct.pack('<HH',i,3),2)
g.run(30); g.st('b11'); g.sh('b11')
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
for f in range(8):
    g.run(1); g.sh('b12_%d'%f); print(f,hex(g.r32(0x3006a1c)))
