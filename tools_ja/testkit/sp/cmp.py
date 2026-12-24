import collections
r=collections.defaultdict(dict)
for l in open('/tmp/sp/rt/all.out'):
    p=l.split()
    if len(p)>=4 and p[1] in ('new','ref'):
        r[p[0]][p[1]]=(int(p[2]),p[3:])
same=diff=0; reads=[]
for k,v in r.items():
    if 'new' in v and v['new'][0]: reads.append(k)
    if 'new' in v and 'ref' in v:
        a,b=v['new'][1],v['ref'][1]
        if a==b: same+=1
        else: diff+=1; print('DIFF',k,[i for i,(x,y) in enumerate(zip(a,b)) if x!=y])
print('same',same,'diff',diff,'reads',reads)
