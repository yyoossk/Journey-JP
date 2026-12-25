import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
for seq in ([12],[11,12],list(range(1,12)),list(range(1,13))):
    g=G(sys.argv[1],sys.argv[2]); bad=None
    for k,i in enumerate(seq):
        run_script(g,b'\x44'+struct.pack('<HH',i,3),2)
        if g.r32(0x3006a1c)!=0x81c8ddd: bad=(k,i); break
    print(seq,bad); g.close()
