import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/final_h')
from f import *
import f
if len(sys.argv)>1: V['jp']['rom']=sys.argv[1]
m=M('se0',('jp','e5'),'trw'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90 .')
for i in range(8):
    m.keys('D W40 .')
    for t in m.G:
        o=m.rd(t,0x07000000,128*8)
        vis=[]
        for k in range(128):
            a0,a1,a2,_=struct.unpack_from('<4H',o,k*8)
            if (a0>>8)&3==2: continue
            vis.append((k,a1&0x1ff,a0&0xff,a2&0x3ff))
        print(i,t,vis[:12])
m.flush('trw_se',2)
