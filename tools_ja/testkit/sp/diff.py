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
d4=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
d5=open('/home/claude/Journey-JP/roms/journey_v105.gba','rb').read()
_,h5=hashes(d5,1); h5=np.unique(h5)
idx,h4=hashes(d4,4)
found=np.isin(h4,h5)
cov=np.zeros(len(d4)+W,dtype=bool)
for k in range(W):
    cov[idx[found]+k]=True
np.save('/tmp/sp/cov.npy',cov[:len(d4)])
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
