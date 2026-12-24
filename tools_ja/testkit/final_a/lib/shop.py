import sys; sys.path.insert(0,'/tmp/final_a/lib'); from j import *
from fa import big
j=J('/tmp/final_a/ss/m39_3.jp.ss')
r=j.walkto((4,3)); j.face('left'); fs=[]; j.press('a',60); fs.append(j.shot('sh1'))
print(r)
seq='A . A w . D . D . D . D . D . D . D . D . D . D . D . D . D . A . U . A . A . A . B . B . B . D A . . B . B . B .'.split() if False else 'A . A . D . D . D . D . D . D . D . D . D . D . D . D . D . D . D . A . A . U . A . A . B . B . B . B . B .'.split()
seqx=' . D . D . D . D . D . D . D . D . D . D . D . D . A . U . A . A . A . B . B . B . D A . . B . B . B .'.split()
k=0
for t in seq:
    if t=='.': fs.append(j.shot('sh2_%02d'%k)); k+=1
    else: j.press({'A':'a','B':'b','D':'down','U':'up'}[t],40)
j.save('/tmp/final_a/ss/shop.jp.ss')
big(fs,'/tmp/final_a/pairs/_shop.png',cols=6,scale=1)
