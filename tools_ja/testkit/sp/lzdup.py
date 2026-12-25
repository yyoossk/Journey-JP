import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import numpy as np, collections, hashlib
d=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
z=np.load(f'{JJP_SCR}/sp/ptrs.npz'); pos,tg=z['pos'],z['tg']
al=pos%4==0
T=np.unique(tg[al]); T=T[(T%4==0)&(T>=0x2DD508)&(T<0x1FF03DC)]
def lzlen(o):
    if d[o]!=0x10: return None
    n=d[o+1]|d[o+2]<<8|d[o+3]<<16
    if n<64 or n>0x40000: return None
    i=o+4; out=0
    while out<n:
        if i>=len(d): return None
        f=d[i]; i+=1
        for b in range(8):
            if out>=n: break
            if f&(0x80>>b):
                x=d[i]<<8|d[i+1]; i+=2
                l=(x>>12)+3; dist=(x&0xFFF)+1
                if dist>out: return None
                out+=l
            else:
                i+=1; out+=1
    if out!=n: return None
    return i-o
grp=collections.defaultdict(list)
for t in T.tolist():
    L=lzlen(t)
    if L: grp[hashlib.md5(d[t:t+L]).digest()].append((t,L))
tot=0;cnt=0;objs=sum(len(v) for v in grp.values())
for k,v in grp.items():
    if len(v)>1:
        tot+=sum(L for _,L in v[1:]); cnt+=len(v)-1
print('lz objects',objs,'dup copies',cnt,'bytes',tot)
