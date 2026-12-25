import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import enc,dec
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
j=open(JJP_ROM,'rb').read()
import numpy as np
a=np.frombuffer(d[:len(d)//4*4],dtype=np.uint32)
def s_at(buf,v):
    if not(0x8000000<=v<0xa000000): return None
    t=v-0x8000000; e=buf.find(b'\xff',t,t+50)
    if e<0: return None
    try: return dec(buf[t:e])
    except Exception: return '?'
for w in sys.argv[1:]:
    t=enc(w)+b'\xff'; i=0
    while True:
        i=d.find(t,i)
        if i<0: break
        if d[i-1] in (0xff,0):
            for s in (np.nonzero(a==0x8000000+i)[0]*4).tolist():
                nb=[s_at(d,int(a[s//4+k])) for k in (-4,-2,2,4)]
                print(w,hex(i),'slot',hex(s),'jp=',s_at(j,struct.unpack_from('<I',j,s)[0]),'| nb',nb)
        i+=1
