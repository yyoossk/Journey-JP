import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
E_=open('roms/journey_v104.gba','rb').read()
J_=open(sys.argv[1],'rb').read()
LO,HI=0x08FA0000,0x08FB8000
res={}
import array
for a in range(0x400000,len(E_)-4,4):
    v=struct.unpack_from('<I',E_,a)[0]
    if LO<=v<HI:
        o=v-0x08000000
        if E_[o-1]!=0xFF: continue
        w=struct.unpack_from('<I',J_,a)[0]
        if not (0x08000000<=w<0x0A000000): continue
        p=w-0x08000000
        eb=E_[o:E_.index(b'\xff',o)]; jb=J_[p:J_.index(b'\xff',p)]
        if eb==jb and sum(1 for x in eb if 0xBB<=x<=0xEE)>=3:
            res.setdefault(o,[]).append(hex(a))
for o in sorted(res): print(hex(o),repr(dec(E_[o:E_.index(b'\xff',o)]))[:70],res[o][:4],len(res[o]))
print(len(res))
