import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_SCR}/fx2.gba')
g.load_state(f'{JJP_SCR}/fxscan/menu.ss')
m=g.read(0x2014400,0x1800)
import struct
for o in range(0,len(m),4):
    v=m[o:o+4]
    if v!=bytes.fromhex('000064ac'):
        print(hex(0x2014400+o), v.hex(), struct.unpack_from('<H',v)[0], struct.unpack_from('<H',v,2)[0]^0xAC64)
g.close()
