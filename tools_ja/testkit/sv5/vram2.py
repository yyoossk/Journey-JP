import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(sys.argv[1]); g.run(1)
v=g.read(0x6000000,0x10000,tmp=f'{JJP_SCR}/sv5/_v.bin')
m=struct.unpack_from('<1024H',v,26*0x800)
used=sorted(set(e&0x3ff for e in m))
print('BG1 tiles used:',[hex(x) for x in used][:80])
print('tile2f..3e data nonzero', [any(v[0x8000+t*32:0x8000+t*32+32]) for t in range(0x2f,0x3f)])
print('tiles 0x3f..0x60 nonzero', [hex(t) for t in range(0x3f,0x80) if any(v[0x8000+t*32:0x8000+t*32+32])])
m2=struct.unpack_from('<1024H',v,27*0x800)
print('BG2 uses', sorted(set(hex(e&0x3ff) for e in m2))[:60])
z=[t for t in range(0x60,0x400) if not any(v[0x8000+t*32:0x8000+t*32+32])]
print('zero tiles from 0x60:', len(z), [hex(t) for t in z[:20]], hex(z[-1]) if z else '')
nz=[t for t in range(0x60,0x400) if any(v[0x8000+t*32:0x8000+t*32+32])]
print('last nonzero', hex(nz[-1]) if nz else None, len(nz))
