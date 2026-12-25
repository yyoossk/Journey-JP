import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import numpy as np, re
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
z=np.load(f'{JJP_SCR}/sp/ptrs.npz'); pos,tg=z['pos'],z['tg']
keep=(pos%4==0)|((pos>=0x2DD508)&(pos<0x49D5E8))
pos,tg=pos[keep],tg[keep]
o=np.argsort(tg); tgs,poss=tg[o],pos[o]
np.savez(f'{JJP_SCR}/sp/ptrs2.npz',pos=pos,tg=tg)
def info(s,e):
    i=np.searchsorted(tgs,s); j=np.searchsorted(tgs,e)
    inside=[(hex(int(poss[k])),hex(int(tgs[k]))) for k in range(i,min(j,i+4))]
    return j-i,inside,hex(int(tgs[i-1])),s-int(tgs[i-1]),hex(int(poss[i-1]))
for b in (b'\x00',b'\xff'):
  runs=[(mm.start(),mm.end()) for mm in re.finditer(re.escape(b)+b'{2048,}',d)]
  for s,e in sorted(runs,key=lambda t:t[0]-t[1])[:45]:
    print(b.hex(),hex(s),hex(e),e-s,info(s,e))
