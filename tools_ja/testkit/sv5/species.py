import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import enc
def sp_base(d):
    s=enc('Bulbasaur')+b'\xff'
    i=d.find(s)
    while i>=0:
        b=i-0x2C-0x108
        if d[b+0x108+0x2C:b+0x108+0x2C+9]==s[:9] and d[b+0x2*0x108+0x2C:b+0x2*0x108+0x2C+7]==enc('Ivysaur'): return b
        i=d.find(s,i+1)
def u16list(d,p):
    p-=0x8000000; out=[]
    while True:
        v=struct.unpack_from('<H',d,p)[0]
        if v==0xFFFF: return out
        out.append(v); p+=2
        if len(out)>2000: return None
