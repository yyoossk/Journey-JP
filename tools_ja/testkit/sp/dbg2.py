import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import pickle,sys,numpy as np, collections
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
import reclaim
z=pickle.load(open(f'{JJP_SCR}/sp/dump.pkl','rb'))
d=z['d']; src=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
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
