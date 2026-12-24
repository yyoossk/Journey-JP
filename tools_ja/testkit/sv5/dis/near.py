import sys,re
f,sites,pats=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(',')
L=open(f).read().split('\n')
addr=[]
for l in L:
    m=re.match(r'\s*([0-9a-f]+):',l); addr.append(int(m.group(1),16) if m else -1)
import bisect
seen=set()
for s in sites:
    a=0x8000000+int(s,16)
    i=bisect.bisect_left(addr,a)
    for j in range(max(0,i-700),min(len(L),i+300)):
        if j in seen: continue
        if any(re.search(r'(movs|cmp|adds|subs)\s+r\d+, #'+p+r'\b',L[j]) for p in pats):
            seen.add(j); print(s,L[j][:60])
