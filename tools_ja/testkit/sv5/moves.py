import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
MV={f'{JJP_ROOT}/roms/journey_v104.gba':0x96f700-0x40,f'{JJP_ROOT}/roms/journey_v105.gba':0xabed40-0x40}
def mname(d,base,i):
    p=struct.unpack_from('<I',d,base+0x40*i)[0]-0x8000000
    return dec(d[p:p+40].split(b'\xff')[0]) if 0<p<len(d) else '?'
