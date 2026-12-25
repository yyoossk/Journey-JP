import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']=sys.argv[1]
from f import *
m=M('se0',('jp','e5'),'trw_w'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90')
for t in m.G:
    lit={'jp':0x0203cd64}.get(t)
    import struct
    g=m.G[t]
    rom=open(V[t]['rom'],'rb').read()
    # find gWindows literal used by GetWindowAttribute-like function in each ROM: search pattern
    pat=bytes.fromhex('4200034b121892009b18d878c0007047')
    o=rom.find(pat); base=struct.unpack_from('<I',rom,o+16)[0]
    w=m.rd(t,base,12*8)
    for i in range(7): print(t,i,list(w[i*12:i*12+6]))
