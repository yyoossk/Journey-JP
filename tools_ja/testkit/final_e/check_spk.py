import os
import re,os,glob,collections,sys
R=os.path.join(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'), 'tr')
def parse(fn):
    D={};cur=None;buf=[]
    for l in open(fn,encoding='utf-8').read().split('\n'):
        m=re.match(r'^@@ ([0-9A-Fa-f]+)',l)
        if m:
            if cur is not None: D[cur]='\n'.join(buf).strip('\n')
            cur=m.group(1);buf=[]
        else: buf.append(l)
    if cur is not None: D[cur]='\n'.join(buf).strip('\n')
    return D
# trainer maps
TM=collections.defaultdict(set)
for fn in ('trainer_names.txt','trainer_names_fr.txt'):
    for l in open(os.path.join(R,fn),encoding='utf-8'):
        l=l.rstrip('\n')
        if '=' in l and not l.startswith('#'):
            k,v=l.split('=',1)
            TM[k].add(v)
            if ' & ' in k and 'と' in v:
                a,b=k.split(' & ');x,y=v.split('と',1)
                TM[a].add(x);TM[b].add(y)
pairs=collections.defaultdict(list)
for f in sorted(glob.glob(R+'/src/*.txt')):
    b=os.path.basename(f); jf=R+'/ja/'+b
    if not os.path.exists(jf): continue
    E=parse(f);J=parse(jf)
    for a,e in E.items():
        j=J.get(a)
        if j is None: continue
        es=re.findall(r'(?:^|\\p|\\n|\\l)([A-Z][A-Za-z.\' &]{1,15}): ',e)
        js=re.findall(r'(?:^|\\p|\\n|\\l)([^『』\\\s]{1,12})『',j)
        if not es and not js: continue
        pairs[(tuple(es),tuple(js))].append((b,a))
        if len(es)!=len(js):
            print('COUNT',b,a,es,js)
            continue
        for x,y in zip(es,js):
            if x in TM and y not in TM[x]:
                print('TRMISMATCH',b,a,x,y,TM[x])
M=collections.defaultdict(collections.Counter)
for (es,js),v in pairs.items():
    if len(es)==len(js):
        for x,y in zip(es,js): M[x][y]+=len(v)
for x,c in sorted(M.items()):
    if len(c)>1: print('INCONS',x,dict(c))
print('speakers',len(M))
for x,c in sorted(M.items()): print(' ',x,dict(c),'TR' if x in TM else '')
