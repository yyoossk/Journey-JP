import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
print(g.rd(0x3006A18,8).hex())
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
print(g.rd(0x3006A18,8).hex())
for k in range(20):
    g.bp(0,20000,'/dev/null'); x=g.rd(0x3006A18,8).hex()
    if x.startswith('0350'): print('corrupt after',k,hex(g.pc())); break
