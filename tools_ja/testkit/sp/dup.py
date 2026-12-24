import numpy as np
exec(open('/tmp/sp/diff2.py').read().split("d4=open")[0])
d4=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
d5=open('/home/claude/Journey-JP/roms/journey_v105.gba','rb').read()
_,h5=hashes(mask(d5),4)
idx,h4=hashes(mask(d4),4)
u5,c5=np.unique(h5,return_counts=True)
u4,inv,c4=np.unique(h4,return_inverse=True,return_counts=True)
pos=np.searchsorted(u5,u4); pos=np.minimum(pos,len(u5)-1)
cc5=np.where(u5[pos]==u4,c5[pos],0)
excess=c4>cc5
# windows in v1.0.4 whose hash is over-represented, ignore trivial (all-zero/ff) windows
a=np.frombuffer(d4,dtype=np.uint8)
ex=excess[inv]
# exclude uniform windows
first=a[idx]; uni=np.ones(len(idx),bool)
for k in range(1,32,4): uni&=a[idx+k]==first
ex&=~uni
print('excess windows',ex.sum()*4)
m=np.zeros(len(d4),bool)
for k in range(32):
    m[np.minimum(idx[ex]+k,len(d4)-1)]=True
x=np.concatenate([[False],m,[False]]);dd=np.diff(x.astype(np.int8))
s=np.nonzero(dd==1)[0];e=np.nonzero(dd==-1)[0]
runs=sorted([(a_,b-a_) for a_,b in zip(s,e) if b-a_>=4096],key=lambda t:-t[1])
print(sum(l for _,l in runs))
for o,l in runs[:50]: print(hex(o),hex(o+l),l)
