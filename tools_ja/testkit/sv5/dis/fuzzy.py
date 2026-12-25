import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,bisect,pickle,difflib;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
from match import funcs,norm,mask
from collections import Counter
import numpy as np
d4,d5=V4(),V5()
f4,f5=funcs(d4),funcs(d5)
def toks(d,i,j): return [mask(norm(d.ins[k])) for k in range(i,j)]
vocab={}
def vec(t):
    v=Counter(t); return v
# precompute v105 bags (only functions length 6..3000)
L5=[(f,toks(d5,i,j)) for f,(i,j) in f5.items()]
mn=sorted(set(x for _,t in L5 for x in t))
mi={m:k for k,m in enumerate(mn)}
M5=np.zeros((len(L5),len(mn)),dtype=np.float32)
for r,(f,t) in enumerate(L5):
    for x in t: M5[r,mi[x]]+=1
N5=np.linalg.norm(M5,axis=1)+1e-9
def best(f):
    i,j=f4[f]; t=toks(d4,i,j)
    v=np.zeros(len(mn),dtype=np.float32)
    for x in t:
        if x in mi: v[mi[x]]+=1
    s=M5@v/(N5*(np.linalg.norm(v)+1e-9))
    cand=np.argsort(-s)[:8]
    res=[]
    for c in cand:
        f5_,t5=L5[c]
        r=difflib.SequenceMatcher(None,t,t5,autojunk=False).ratio()
        res.append((r,f5_))
    res.sort(reverse=True)
    return res[0],t
if __name__=='__main__':
    lo,hi=int(sys.argv[1],16),int(sys.argv[2],16)
    out={}
    for f in sorted(f4):
        if lo<=f<hi:
            (r,g),_=best(f); out[f]=(g,r)
            print('%x -> %x %.2f'%(f,g,r))
    pickle.dump(out,open(f'{JJP_TK}/sv5/dis/fz_%x.pkl'%lo,'wb'))
