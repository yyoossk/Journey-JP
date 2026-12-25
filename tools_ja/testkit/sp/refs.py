import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import numpy as np, re, bisect
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
a=np.frombuffer(d,dtype=np.uint8); n=len(a)-3
v=(a[:n].astype(np.uint32)|(a[1:n+1].astype(np.uint32)<<8)|(a[2:n+2].astype(np.uint32)<<16)|(a[3:n+3].astype(np.uint32)<<24))
m=(v>>25)==4  # 0x08000000..0x09FFFFFF
pos=np.nonzero(m)[0]; tg=(v[m]&0x01FFFFFF)
al=pos%4==0
np.savez(f'{JJP_SCR}/sp/ptrs.npz',pos=pos,tg=tg)
order=np.argsort(tg); tgs=tg[order]; poss=pos[order]
def info(s,e):
    i=np.searchsorted(tgs,s); j=np.searchsorted(tgs,e)
    inside=[(hex(int(poss[k])),hex(int(tgs[k]))) for k in range(i,min(j,i+5))]
    below=int(tgs[i-1]) if i>0 else -1
    # aligned refs below
    return j-i,inside,hex(below),s-below
for b in (b'\x00',b'\xff'):
  runs=[(mm.start(),mm.end()) for mm in re.finditer(re.escape(b)+b'{4096,}',d)]
  for s,e in sorted(runs,key=lambda t:t[0]-t[1]):
    print(b.hex(),hex(s),hex(e),e-s,info(s,e))
