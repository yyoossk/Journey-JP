import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import enc
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba'); g.load_state(f'{JJP_SCR}/sv5/bag_full.ss'); g.run(2)
m=g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/sv5/_ew.bin')
s=enc('スーパーボール')
i=m.find(s)
while i>=0:
    print('str',hex(0x2000000+i), m[i-8:i+20].hex())
    p=struct.pack('<I',0x2000000+i); j=m.find(p)
    while j>=0: print('  ptr at',hex(0x2000000+j), m[j-16:j+16].hex()); j=m.find(p,j+1)
    # also ptr to slightly before (prefix chars)
    for d in range(1,12):
        p=struct.pack('<I',0x2000000+i-d); j=m.find(p)
        if j>=0: print('  ptr-%d at'%d,hex(0x2000000+j), m[j-16:j+16].hex())
    i=m.find(s,i+1)
