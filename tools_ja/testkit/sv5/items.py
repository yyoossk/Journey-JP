import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
def items(f,B):
    d=open(f,'rb').read(); out=[]
    i=0
    while True:
        o=B+48*i
        nm=struct.unpack_from('<I',d,o+0x14)[0]
        if not (0x8000000<=nm<0xA000000): break
        out.append((i,dec(d[nm-0x8000000:nm-0x8000000+30].split(b'\xff')[0])))
        i+=1
    return d,out
