import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
a=g.rd(0x3000000,0x8000)
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
g.run(1)
b=g.rd(0x3000000,0x8000)
diff=[i for i in range(0x8000) if a[i]!=b[i]]
# group
runs=[];s=None;p=None
for i in diff:
    if s is None or i>p+16: 
        if s is not None: runs.append((s,p))
        s=i
    p=i
runs.append((s,p))
for s,e in runs: print(hex(0x3000000+s),hex(0x3000000+e))
print(a[0x6A18:0x6A30].hex()); print(b[0x6A18:0x6A30].hex())
