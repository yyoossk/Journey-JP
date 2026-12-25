import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','team2')
run_script(g,b''.join(b'\x44'+struct.pack('<HH',i,3) for i in range(1,790)),20)
g.run(60000); g.st('itA'); 
run_script(g,b''.join(b'\x44'+struct.pack('<HH',i,3) for i in range(790,1011)),20)
g.run(20000); g.st('items1'); print(hex(g.r32(0x3006a1c)))
g.pk('b',1,30); g.pk('start',1,80); g.pk('down',2,30); g.pk('a',1,150); g.st('items0'); g.sh('it0')
