import numpy as np
exec(open('/tmp/sp/diff2.py').read().split("d4=open")[0])
d4=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
d5=open('/home/claude/Journey-JP/roms/journey_v105.gba','rb').read()
i5,h5=hashes(mask(d5),4); h5=h5[(i5>=0x30BF00)&(i5<0x1F2E4A8)]
i4,h4=hashes(mask(d4),4); sel=(i4>=0x2DD508)&(i4<0x1FF03DC); i4,h4=i4[sel],h4[sel]
a=np.frombuffer(d4,dtype=np.uint8)
first=a[i4]; uni=np.ones(len(i4),bool)
for k in range(1,32): uni&=a[i4+k]==first
u5,c5=np.unique(h5,return_counts=True)
u4,inv,c4=np.unique(h4,return_inverse=True,return_counts=True)
p=np.minimum(np.searchsorted(u5,u4),len(u5)-1); cc5=np.where(u5[p]==u4,c5[p],0)
ex=((c4>cc5)&(cc5>0))[inv]&~uni
miss=(cc5==0)[inv]&~uni
print('dup-excess windows bytes',ex.sum()*4,'missing',miss.sum()*4, 'uniform',uni.sum()*4)
m=np.zeros(len(d4),bool)
for k in range(32): m[i4[ex]+k]=True
x=np.concatenate([[False],m,[False]]);dd=np.diff(x.astype(np.int8))
s=np.nonzero(dd==1)[0];e=np.nonzero(dd==-1)[0]
runs=sorted([(a_,b-a_) for a_,b in zip(s,e) if b-a_>=2048],key=lambda t:-t[1])
print(sum(l for _,l in runs))
for o,l in runs[:40]: print(hex(o),hex(o+l),l)
