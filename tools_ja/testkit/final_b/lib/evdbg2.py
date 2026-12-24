import sys; sys.path.insert(0,'/tmp/final_b/lib'); from j import *
sp=int(sys.argv[1]); rng=sys.argv[2:]
j=J('/tmp/final_b/_pre%d.ss'%sp)
open('/tmp/final_b/_rw.txt','w').write('\n'.join(rng)+'\n')
j.g.rwatch('/tmp/final_b/_rw.txt'); j.press('a',60)
n=j.g.rlog('/tmp/final_b/_rl.txt'); print('reads',n); print(open('/tmp/final_b/_rl.txt').read()[:1500])
