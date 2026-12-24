import sys,re,bisect
f=sys.argv[1]; L=open(f).read().split('\n')
addr=[]
for l in L:
    m=re.match(r'\s*([0-9a-f]+):',l); addr.append(int(m.group(1),16) if m else -1)
def func(a):
    i=bisect.bisect_left(addr,a)
    s=i
    while s>0 and not re.search(r'push\s+\{.*lr\}',L[s]): s-=1
    e=s+1
    while e<len(L) and not re.search(r'push\s+\{.*lr\}',L[e]): e+=1
    return s,e
if __name__=='__main__':
    done=set()
    for x in sys.argv[2].split(','):
        s,e=func(0x8000000+int(x,16))
        if s in done: continue
        done.add(s)
        print('=== func', L[s][:10], 'lines', e-s)
        if len(sys.argv)>3: print('\n'.join(l[:72] for l in L[s:e]))
