import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
sp=int(sys.argv[1]); rng=sys.argv[2:]
j=J('/tmp/fixfb_w/_pre%d.ss'%sp)
open('/tmp/fixfb_w/_rw.txt','w').write('\n'.join(rng)+'\n')
j.g.rwatch('/tmp/fixfb_w/_rw.txt'); j.press('a',60)
n=j.g.rlog('/tmp/fixfb_w/_rl.txt'); print('reads',n); print(open('/tmp/fixfb_w/_rl.txt').read()[:1500])
