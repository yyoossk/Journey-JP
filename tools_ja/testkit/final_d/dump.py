import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec,decj
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
j=open(sys.argv[3] if len(sys.argv)>3 else JJP_ROM,'rb').read()
def s(buf,v,f):
    if not(0x8000000<=v<0xa000000): return '-'
    t=v-0x8000000; e=buf.find(b'\xff',t,t+80)
    if e<0: return '-'
    try: return f(buf[t:e])
    except Exception: return '?'
lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
for a in range(lo,hi,4):
    v=struct.unpack_from('<I',d,a)[0]; w=struct.unpack_from('<I',j,a)[0]
    print(hex(a),s(d,v,dec),'=>',s(j,w,decj))
