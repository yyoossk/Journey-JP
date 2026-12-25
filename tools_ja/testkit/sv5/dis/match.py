import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,bisect,pickle;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
from collections import defaultdict
def funcs(d):
    out={}
    fs=d.fs
    for k,f in enumerate(fs[:-1]):
        nf=fs[k+1]
        i=d.idx(f); j=d.idx(nf)
        if j-i<6 or j-i>3000: continue
        out[f]=(i,j)
    return out
def norm(ins):
    ins=ins.split('@')[0].strip()
    ins=re.sub(r'0x[0-9a-f]{6,}', 'T', ins)               # 飛び先
    ins=re.sub(r'\[pc, #0x[0-9a-f]+\]','[pc]',ins)
    return ins
def mask(ins): return re.sub(r'#-?0x[0-9a-f]+|#\d+','#I',ins)
def sig(d,i,j): return tuple(mask(norm(d.ins[k])) for k in range(i,j))
d4,d5=V4(),V5()
f4,f5=funcs(d4),funcs(d5)
idx5=defaultdict(list)
for f,(i,j) in f5.items(): idx5[sig(d5,i,j)].append(f)
pairs={}
for f,(i,j) in f4.items():
    c=idx5.get(sig(d4,i,j))
    if c and len(c)==1: pairs[f]=c[0]
pickle.dump(pairs,open(f'{JJP_TK}/sv5/dis/pairs.pkl','wb'))
print(len(f4),len(f5),len(pairs))
