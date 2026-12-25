import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
sys.path.insert(0,f'{JJP_TK}/play104_c_lib'); sys.path.insert(0,f'{JJP_TK}/sv5')
from party import decode
from species import u16list
ss=sys.argv[1]; mv=int(sys.argv[2])
g=GBA(f'{JJP_SCR}/sv5/my.gba'); g.load_state(ss); g.run(2)
d=open(f'{JJP_SCR}/sv5/my.gba','rb').read()
for i in range(6):
    m=g.read(0x2036130+100*i,100,tmp=f'{JJP_SCR}/sv5/_p.bin')
    sp,mvs=decode(m)
    p=struct.unpack_from('<I',d,0x9C5278+0x108*sp+0x98)[0]
    print(i,sp,mvs, mv in u16list(d,p))
