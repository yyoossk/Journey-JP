import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
v,st,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
g=G(v,st)
for i in range(1,n):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
    if g.r32(0x3006a1c)!=0x81c8ddd: print(v,'cb2 change at',i,hex(g.r32(0x3006a1c))); break
g.st('g72'); g.pk('start',1,60); print(v,'after start',hex(g.r32(0x3006a1c)),i)
