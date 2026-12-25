import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct; sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
d=g.read(0x03000000,0x8000,tmp=f'{JJP_SCR}/final_b/_s.bin')
for o in range(0,0x8000,4):
    p=struct.unpack_from('<I',d,o)[0]
    if 0x02000000<=p<0x0203F000:
        b=g.read(p,8,tmp=f'{JJP_SCR}/final_b/_s2.bin')
        if b[4]==int(sys.argv[3]) and b[5]==int(sys.argv[4]): print(hex(0x03000000+o),hex(p),struct.unpack_from('<hh',b,0))
