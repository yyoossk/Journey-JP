import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/ngx.sav'); g.load_state(f'{JJP_SCR}/sv5/n6.ss'); g.run(2)
ram=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/sv5/_r.bin')
for o in range(0,0x40000-100,4):
    pid,otid=struct.unpack_from('<II',ram,o)
    if pid==0 and otid==0: continue
    flags=ram[o+0x13]
    if not flags&2: continue
    k=pid^otid
    w=[struct.unpack_from('<I',ram,o+0x20+4*i)[0]^k for i in range(12)]
    cs=sum((x&0xffff)+(x>>16) for x in w)&0xffff
    if cs==struct.unpack_from('<H',ram,o+0x1c)[0]: print(hex(0x2000000+o))
