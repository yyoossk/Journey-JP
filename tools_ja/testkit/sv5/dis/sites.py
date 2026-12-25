import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,re,bisect;sys.path.insert(0,f'{JJP_TK}/sv5/dis');from lib import *
d=V4()
def targets(f,nf):
    t=set()
    for k in range(d.idx(f),d.idx(nf)):
        m=re.match(r'b\w*\s+0x([0-9a-f]+)',d.ins[k])
        if m and not d.ins[k].startswith('bl'): t.add(int(m.group(1),16))
    return t
def simple(ins):
    return not re.match(r'(b|bl|bx|pop|push|ldr\s+r\d, \[pc|add\s+r\d, pc|cmp|cmn|tst)\b',ins) and 'pc' not in ins
res=[]
for i,ins in enumerate(d.ins):
    if not (ins.startswith('ldr') and 'pc,' in ins and d.lit(i)==0x30054E0): continue
    f=d.func(d.addr[i]); nf=d.fs[bisect.bisect_right(d.fs,f)]
    rS=ins.split()[1].rstrip(',')
    T=targets(f,nf)
    k=i+1
    while k<d.idx(nf):
        m=re.match(r'ldr\s+(r\d+), \[%s(?:, #0x0)?\]$'%rS,d.ins[k])
        if m:
            rB=m.group(1)
            for q in range(k+1,min(k+16,d.idx(nf))):
                mm=re.match(r'(adds|add)\s+(r\d+), (r\d+)(?:, (r\d+))?$',d.ins[q])
                if mm and rB in mm.groups()[1:]:
                    g=mm.groups()
                    if g[3] is None: rd,ro=g[1],g[2]   # add rd, ro  (rd=rB)
                    else:
                        rd=g[1]; ro=g[3] if g[2]==rB else g[2]
                    prev=d.ins[q-1]; nxt=d.ins[q+1]
                    a=d.addr[q]
                    pick=None
                    if simple(prev) and a not in T and not re.search(r'\b%s\b'%ro, prev.split(',')[0]): pick=('pre',d.addr[q-1],prev)
                    elif simple(nxt) and d.addr[q+1] not in T: pick=('post',a,nxt)
                    res.append((d.addr[i],f,a,rd,ro,pick))
                    print('%x f=%x adds@%x rd=%s ro=%s  %s'%(d.addr[i],f,a,rd,ro,pick))
                    break
                if re.match(r'(ldr|str)\w*\s+\w+, \[%s'%rB,d.ins[q]) or re.search(r'\bmov\s+r\d+, %s\b'%rB,d.ins[q]):
                    print('%x f=%x OTHER use %x: %s'%(d.addr[i],f,d.addr[q],d.ins[q])); break
            k2=k
            # continue: there may be more ldr rB,[rS] in loops
            k=k+1
            continue
        k+=1
        if k>i+60: break
