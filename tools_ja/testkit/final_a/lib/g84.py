import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','pre12')
pcs=[]
for i in range(4000):
    pcs.append((g.pc(),int(g.cmd('reg',14),16),int(g.cmd('reg',13),16)))
    g.bp(0,1,'/dev/null')
bad=next(i for i,p in enumerate(pcs) if (p[2]>>24)!=3)
print('sp bad at',bad)
for p in pcs[max(0,bad-80):bad+3]: print('%08X lr %08X sp %08X'%p)
