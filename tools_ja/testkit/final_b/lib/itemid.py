import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import enc,decj
d=open(f'{JJP_SCR}/final_b/jp.gba','rb').read()
# find relocated item table: entries 0x30, name ptr at +0x14 ; old base 0x8C8524
def names(base,n):
    out={}
    for i in range(n):
        p=struct.unpack_from('<I',d,base+0x30*i+0x14)[0]-0x8000000
        if 0<p<len(d): out[i]=decj(d[p:d.find(b'\xff',p)])
    return out
if __name__=='__main__':
    base=0x8C8524
    # relocated: ptr to luxury name at 0x11ff050 => base = 0x11ff050-0x14-14*0x30
    nb=0x11ff050-0x14-14*0x30
    nm=names(nb,1016)
    for q in sys.argv[1:]:
        print(q,[(i,v) for i,v in nm.items() if q in v][:10])
