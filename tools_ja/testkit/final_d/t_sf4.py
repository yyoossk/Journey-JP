from f import *
import random
m=M('sf3',('jp','e5'),'sf4')
res={}
for t,g in m.G.items():
    random.seed(1)
    for i in range(200):
        d=random.choice(['up','up','left','right','down'])
        g.hold(d); g.run(32); g.hold('none'); g.run(2)
        if not m.in_ow(t):
            g.run(30)
            if not m.in_ow(t): res[t]=i; break
print(res, m.loc())
m.run(600); m.keys('.')
m.save('sf4')
for k in 'A . D . A . B . R . A . B . A W200 . A W200 . A W200 .'.split():
    m.keys(k if k=='.' else k+' W60')
m.flush('sf4',2)
