import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp=f'{JJP_SCR}/sv5/_ew%d.bin'%base)
  for o in range(0,n-16,4):
    a,b,c=struct.unpack_from('<3I',m,o); t,ms=struct.unpack_from('<HH',m,o+12)
    if a>>24 in (2,3) and b>>24==8 and c>>24==8 and t in (179,180,181,182) :
        print(hex(base+o),hex(a),hex(b),hex(c),t,ms)
        it=g.read(a,24,tmp=f'{JJP_SCR}/sv5/_x.bin'); print('  items',it.hex())
