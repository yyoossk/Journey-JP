import numpy as np
exec(open('/tmp/sp/diff2.py').read().split("d4=open")[0])
d4=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
a=np.frombuffer(d4,dtype=np.uint8)
i4,h4=hashes(a,4); sel=(i4>=0x2DD508)&(i4<0x1FF03DC); i4,h4=i4[sel],h4[sel]
first=a[i4]; uni=np.ones(len(i4),bool)
for k in range(1,32): uni&=a[i4+k]==first
# also low-entropy windows (<=2 distinct values) skip
i4,h4=i4[~uni],h4[~uni]
o=np.argsort(h4,kind='stable'); hs=h4[o]; is_=i4[o]
dup=np.zeros(len(hs),bool); dup[1:]=hs[1:]==hs[:-1]   # not the first occurrence
ex=np.zeros(len(a),bool)
for k in range(32): ex[is_[dup]+k]=True
x=np.concatenate([[False],ex,[False]]);dd=np.diff(x.astype(np.int8))
s=np.nonzero(dd==1)[0];e=np.nonzero(dd==-1)[0];L=e-s
for th in (64,256,1024,4096): print(th,int(L[L>=th].sum()),int((L>=th).sum()))
for j in np.argsort(-L)[:10]: print(hex(int(s[j])),int(L[j]))
