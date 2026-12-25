import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
for a in (0x80002E0,0x8000334,0x8000330):
    g=G('jp','b11')
    run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
    n=g.bp(a,1500000,f'{JJP_SCR}/final_a/bp.log'); print(hex(a),n); print(open(f'{JJP_SCR}/final_a/bp.log').read()[-600:]); g.close()
