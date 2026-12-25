import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import numpy as np, sys
W=32
def hashes(d, step):
    a=np.frombuffer(d,dtype=np.uint8)
    n=len(a)-W
    idx=np.arange(0,n,step)
    h=np.zeros(len(idx),dtype=np.uint64)
    for k in range(0,W,8):
        v=np.zeros(len(idx),dtype=np.uint64)
        for j in range(8):
            v|=a[idx+k+j].astype(np.uint64)<<np.uint64(8*j)
        h=h*np.uint64(0x9E3779B97F4A7C15)^v
    return idx,h
d4=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
d5=open(f'{JJP_ROOT}/roms/journey_v105.gba','rb').read()
_,h5=hashes(d5,1); h5=np.unique(h5)
idx,h4=hashes(d4,4)
found=np.isin(h4,h5)
cov=np.zeros(len(d4)+W,dtype=bool)
for k in range(W):
    cov[idx[found]+k]=True
np.save(f'{JJP_SCR}/sp/cov.npy',cov[:len(d4)])
# report uncovered runs >= 1024 in 0x2DD508..0x1FF03DC
c=cov[:len(d4)]
lo,hi=0x2DD508,0x1FF03DC
x=np.concatenate([[True],c[lo:hi],[True]])
dd=np.diff(x.astype(np.int8))
s=np.nonzero(dd==-1)[0]; e=np.nonzero(dd==1)[0]
runs=[(lo+a,b-a) for a,b in zip(s,e) if b-a>=2048]
tot=sum(l for _,l in runs)
print('total uncovered>=2K',tot, 'all uncovered', int((~c[lo:hi]).sum()))
for o,l in sorted(runs,key=lambda t:-t[1])[:80]: print(hex(o),hex(o+l),l)
