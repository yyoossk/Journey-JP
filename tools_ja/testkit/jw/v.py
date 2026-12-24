from h import *
import sys
def eqlen(a,b,mx=100000):
    n=0
    while n<mx and a+n<len(O) and b+n<len(N) and O[a+n]==N[b+n]: n+=1
    return n
def check(a,guess=None,L=48):
    c=find_all(N,O[a:a+L])
    s='%07X: cands=%s' % (a, [(hex(x),eqlen(a,x)) for x in c[:4]])
    if guess is not None: s+=' guess=%X eq=%d'%(guess,eqlen(a,guess))
    s+=' oldrefs=%d'%len(ptrs(O,a))
    if c: s+=' newrefs=%s'%[len(ptrs(N,x)) for x in c[:4]]
    print(s)
if __name__=='__main__':
    for x in sys.argv[1:]: check(int(x,16))
