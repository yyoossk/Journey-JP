import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
nb=int(sys.argv[3],16); stride=int(sys.argv[4])
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
  m=g.read(base,n,tmp=f'{JJP_SCR}/sv5/_ew%d.bin'%base)
  for k in (0,1):
    p=struct.pack('<I',nb+stride*k); j=m.find(p)
    while j>=0:
        print(k,'ptr at',hex(base+j), m[j-8:j+24].hex()); j=m.find(p,j+1)
