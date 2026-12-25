import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/u5c.ss'); g.run(1)
v=g.read(0x6000000,0x10000,tmp=f'{JJP_SCR}/sv5/_v.bin')
io=g.read(0x4000000,0x60,tmp=f'{JJP_SCR}/sv5/_io.bin')
for b in range(4):
    cnt=struct.unpack_from('<H',io,8+2*b)[0]
    print('BG',b,hex(cnt),'char',(cnt>>2)&3,'map',(cnt>>8)&31,'prio',cnt&3)
# find tilemap with 0x2f,0x30,0x31,0x32 sequence
for o in range(0,0x10000-8,2):
    if struct.unpack_from('<4H',v,o)==(0x2f,0x30,0x31,0x32) or [x&0x3ff for x in struct.unpack_from('<4H',v,o)]==[0x2f,0x30,0x31,0x32]:
        print('map at',hex(o),'screenblock',o//0x800,'entry',(o%0x800)//2, hex(struct.unpack_from('<H',v,o)[0]))
s=g.r32(0x203c2ec); print('sStorage',hex(s))
open(f'{JJP_SCR}/sv5/vram.bin','wb').write(v)
