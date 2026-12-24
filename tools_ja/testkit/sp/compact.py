import pickle, numpy as np, sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
z=pickle.load(open('/tmp/sp/dump.pkl','rb'))
d=z['d']; src=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
free=np.zeros(len(d),bool)
for a,b in z['iv']: free[a:b]=True
# movable in-place strings: in refs, not done, not protect, d != src at t (translated) 
mov=np.zeros(len(d),bool); nm=0; jb=0
for t,ps in z['refs'].items():
    if t in z['done'] or t in z['protect']: continue
    e=src.find(b'\xff',t,t+4000)
    if e<0: continue
    if d[t:e+1]==src[t:e+1]: continue  # untranslated
    je=d.find(b'\xff',t,e+1)
    mov[t:e+1]=True; nm+=1; jb+=je-t+1
print('movable',nm,'jp bytes',jb)
both=free|mov
def runs(m,th):
    x=np.concatenate([[False],m,[False]]);dd=np.diff(x.astype(np.int8))
    s=np.nonzero(dd==1)[0];e=np.nonzero(dd==-1)[0]
    L=e-s
    return s,L
for th in (256,1024,4096,16384):
    s,L=runs(both,th); k=L>=th
    print(th,int(L[k].sum()),int(k.sum()), 'max',int(L.max()))
s,L=runs(both,0); o=np.argsort(-L)[:15]
for i in o: print(hex(int(s[i])),int(L[i]))
# cost: jp bytes of movable strings inside blocks >=1024
s,L=runs(both,0); k=L>=1024
cost=0; gain=0
starts=sorted(t for t in z['refs'] if mov[t])
import bisect
for a,l in zip(s[k],L[k]):
    i=bisect.bisect_left(starts,a); j=bisect.bisect_left(starts,a+l)
    c=0
    for t in starts[i:j]:
        je=d.find(b'\xff',t); c+=je-t+1
    cost+=c; gain+=l
print('blocks>=1K gain',gain,'jp cost',cost, 'already-free inside', int(free[np.concatenate([np.arange(a,a+l) for a,l in zip(s[k],L[k])])].sum()))
