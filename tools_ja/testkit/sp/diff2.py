import numpy as np
W=32
def mask(d):
    a=np.frombuffer(d,dtype=np.uint8).copy()
    u=a[:len(a)//4*4].view(np.uint32)
    top=u>>24
    m=(top==8)|(top==9)
    u[m]=0x08ABCDEF
    return a
def hashes(a, step):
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
_,h5=hashes(mask(d5),4); h5=np.unique(h5)
idx,h4=hashes(mask(d4),4)
found=np.isin(h4,h5)
cov=np.load('/tmp/sp/cov.npy')
for k in range(W):
    cov[np.minimum(idx[found]+k,len(cov)-1)]=True
np.save('/tmp/sp/cov2.npy',cov)
lo,hi=0x2DD508,0x1FF03DC
x=np.concatenate([[True],cov[lo:hi],[True]])
dd=np.diff(x.astype(np.int8))
s=np.nonzero(dd==-1)[0]; e=np.nonzero(dd==1)[0]
runs=[(lo+a,b-a) for a,b in zip(s,e) if b-a>=1024]
print('total uncovered>=1K',sum(l for _,l in runs), 'all', int((~cov[lo:hi]).sum()))
for o,l in sorted(runs,key=lambda t:-t[1])[:60]: print(hex(o),hex(o+l),l)
