import pickle,sys,numpy as np, collections
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
import reclaim
z=pickle.load(open('/tmp/sp/dump.pkl','rb'))
d=z['d']; src=open('/home/claude/Journey-JP/roms/journey_v104.gba','rb').read()
free=np.zeros(len(d)+1,bool)
for a,b in z['iv']: free[a:b]=True
tgs,poss=reclaim._ptr_table(d)
anc=reclaim._thumb_anchor_uses(src,0x2DD508)
anc_m=np.zeros(len(d)+1,bool)
for A,n in anc.items(): anc_m[A:A+n]=True
import script_guard
sb=script_guard.bad_slots(src)
why=collections.Counter()
lo,hi=0x478F06,0x478F06+96513
for t in sorted(z['refs']):
    if not lo<=t<hi: continue
    ps=z['refs'][t]
    e=src.find(b'\xff',t,t+4000); je=d.find(b'\xff',t,e+1)
    if t in z['done']: why['done']+=1; continue
    if t in z['protect']: why['protect']+=1; continue
    if je<0 or set(d[je:e+1])!={0xff}: why['content']+=1; continue
    if anc_m[t:e+1].any(): why['anchor']+=1; continue
    if any(p in sb for p in range(t,e+1)): why['script']+=1; continue
    if free[t:je+1].any(): why['free']+=1; continue
    live=[p for p in ps if p%4==0 or 0x2DD508<=p<0x49D5E8]
    i,j=np.searchsorted(tgs,t),np.searchsorted(tgs,e+1)
    if j-i!=len(live): why['ptrcount %d/%d'%(j-i,len(live)) if j-i<5 else 'many']+=1; 
    elif set(poss[i:j].tolist())!=set(live): why['ptrset']+=1
    elif (tgs[i:j]!=t).any(): why['inner']+=1
    else: why['ok']+=1
print(why)
print(sorted(anc.items(), key=lambda x:-x[1])[:5], len(anc))
print('anchor bytes in region', int(anc_m[lo:hi].sum()))
cnt=collections.Counter(); ex=[]
for t in sorted(z['refs']):
    if not lo<=t<hi or t in z['done']: continue
    ps=z['refs'][t]
    e=src.find(b'\xff',t,t+4000)
    live=set(p for p in ps if p%4==0 or 0x2DD508<=p<0x49D5E8)
    i,j=np.searchsorted(tgs,t),np.searchsorted(tgs,e+1)
    for p,tg in zip(poss[i:j].tolist(),tgs[i:j].tolist()):
        if p not in live:
            k=('al' if p%4==0 else 'un')+(' inner' if tg!=t else '')+' %X'%(p>>20)
            cnt[k]+=1
            if len(ex)<12: ex.append((hex(t),hex(p),hex(tg), p in ps))
print(cnt.most_common(20)); print(ex)
