import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,json
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import dec
r4=open(f'{JJP_ROOT}/roms/journey_v104.gba','rb').read()
r5=open(f'{JJP_ROOT}/roms/journey_v105.gba','rb').read()
def raw(d,lo,hi):
    pos=lo
    for p in d[lo:hi].split(b'\xff'):
        a=pos; pos+=len(p)+1
        if 3<=len(p)<=1500: yield a,p
def ok(t):
    letters=sum(c.isascii() and c.isalpha() for c in t)
    return letters>=3 and letters>=len(t)*0.45 and not any(0x3040<=ord(c)<=0x30ff for c in t)
def diff(a,b,lo,hi):
    out=[];seen=set()
    for ad,p in raw(a,lo,hi):
        try: t=dec(p)
        except Exception: continue
        if not ok(t): continue
        key=p[-40:]+b'\xff'
        if key in seen: continue
        seen.add(key)
        if b.find(key)<0:
            # also try the whole without trailing FF (text ending differently)
            out.append((ad,t))
    return out
new=diff(r5,r4,0x200000,0x1f2e4a8)
gone=diff(r4,r5,0x200000,0x1ff03dc)
print(len(new),len(gone))
with open('new.txt','w') as f:
    for a,t in new: f.write('%x\t%s\n'%(a,t))
with open('gone.txt','w') as f:
    for a,t in gone: f.write('%x\t%s\n'%(a,t))
