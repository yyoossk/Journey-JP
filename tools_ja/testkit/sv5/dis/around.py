import sys;sys.path.insert(0,'/tmp/sv5/dis');from lib import *
d=V4() if sys.argv[1]=='4' else V5()
lit=int(sys.argv[2],16); fs=[int(x,16) for x in sys.argv[3].split(',')]; B,A=int(sys.argv[4]),int(sys.argv[5])
for i,ins in enumerate(d.ins):
    if ins.startswith('ldr') and 'pc,' in ins and d.lit(i)==lit and d.func(d.addr[i]) in fs:
        print('== %x in %x'%(d.addr[i],d.func(d.addr[i])))
        for j in range(i-B,i+A):
            ii=d.ins[j]; v=d.lit(j) if ('pc,' in ii and ii.startswith('ldr')) else None
            print('  %x %s%s'%(d.addr[j]&0xfffff,ii.replace('\t',' ')[:32],' ='+hex(v) if v is not None else ''))
