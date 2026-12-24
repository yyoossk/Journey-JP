import sys,bisect;sys.path.insert(0,'/tmp/sv5/dis');from lib import *
d=V4() if sys.argv[1]=='4' else V5()
for x in sys.argv[2:]:
    f=int(x,16); nf=d.fs[bisect.bisect_right(d.fs,f)]
    i=d.idx(f); j=d.idx(nf)
    print('== %x size %x callers %d'%(f,nf-f,d.ncallers(f)))
    for k in range(i,j):
        ins=d.ins[k]; v=d.lit(k) if ('pc,' in ins and ins.startswith('ldr')) else None
        print('%x %s%s'%(d.addr[k]&0xffff,ins.replace('\t',' ')[:34],'  ='+hex(v) if v is not None else ''))
