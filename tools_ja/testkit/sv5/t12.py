import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(f'{JJP_SCR}/sv5/bag_full.ss'); g.run(2)
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp=f'{JJP_SCR}/sv5/_ew%d.bin'%base)
  for o in range(0,n-24,4):
    a=struct.unpack_from('<6I',m,o)
    # pattern: x,k,y,k+1,z,k+2 with ptr like
    if a[3]==a[1]+1 and a[5]==a[1]+2 and a[1]<4 and a[0]>>24 in (2,3,8,9) and a[2]>>24 in (2,3,8,9) and a[0]!=a[2]:
        print(hex(base+o),[hex(x) for x in a])
