import sys; sys.path.insert(0,'/tmp/fixfb_w/lib'); from j import *
sp=int(sys.argv[1]); rng=sys.argv[2:]
j=J('/tmp/fixfb_w/ft/pt%d.ss'%sp); additem(j,213,3); j.run(200)
open('/tmp/fixfb_w/_rw.txt','w').write('\n'.join(rng)+'\n')
j.g.rwatch('/tmp/fixfb_w/_rw.txt')
for k in ['start','down','a']: j.press(k,60 if k!='a' else 80)
for k in ['right']*5: j.press(k,40)
j.press('a',40); j.press('a',40); j.press('a',60)
n=j.g.rlog('/tmp/fixfb_w/_rl.txt'); print('reads',n); 
import collections; c=collections.Counter(l.split()[0]+' '+l.split()[1] for l in open('/tmp/fixfb_w/_rl.txt'))
print(c.most_common(30))
