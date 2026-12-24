# usage: merge2.py src ja add  -> writes ja in src order; existing ja lines kept
import sys
def parse(p):
    d={};order=[];cur=None
    for line in open(p,encoding='utf-8'):
        line=line.rstrip('\n')
        if line.startswith('@@ '):
            cur=line[3:].strip();order.append(cur);d[cur]=None
        elif cur is not None and d[cur] is None and line!='':
            d[cur]=line
    return order,d
src,ja,add=sys.argv[1:4]
so,_=parse(src)
try: _,jd=parse(ja)
except FileNotFoundError: jd={}
_,ad=parse(add)
out=[];miss=[]
for k in so:
    v=jd.get(k)
    if v is None: v=ad.get(k)
    if v is None: miss.append(k); continue
    out.append(f'@@ {k}\n{v}\n')
extra=set(ad)-set(so)
open(ja,'w',encoding='utf-8').write('\n'.join(out))
print('missing',miss,'extra',extra)
