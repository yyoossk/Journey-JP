import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *
sys.path.insert(0,f'{JJP_TK}/play104_c_lib'); from party import decode
g=G('e4',sav=f'{JJP_SCR}/v104/t.sav'); g.run(400)
for i in range(12): g.pk('a',1,60)
g.run(200)
print(g.rd(0x2036120,16).hex())
for i in range(6):
    m=g.rd(0x2036130+100*i,100); print(i,decode(m), m[0x54], struct.unpack_from('<H',m,0x56))
g.st('t104')
j=G('jp','intro3'); print(j.rd(0x2036120,16).hex())
e=G('en','intro3'); print(e.rd(0x203c004,16).hex())
