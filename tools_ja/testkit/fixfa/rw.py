import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('en','team'); g.run(300); g.keys('S A w120 A w120 R w60')
open('/tmp/fixfa/rw.txt','w').write('8A8D7A8 8A8D80E\n8A8D784 8A8D7A8\n8A8D810 8A8D850\n')
print(g.rwatch('/tmp/fixfa/rw.txt'))
g.press('right',6,10); g.run(30)
print(g.rlog('/tmp/fixfa/rl.txt'))
import collections
L=open('/tmp/fixfa/rl.txt').read().split('\n'); print(L[:5]); 
c=collections.Counter(l.split()[0] if l else '' for l in L); print(c.most_common(10))
