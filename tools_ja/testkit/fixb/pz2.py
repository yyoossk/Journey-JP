from fb import *
d=Duo('fb_pq')
seq=['a','a','a','a','b','b','down','a','a','b','b','b','down','a','a']
for k,key in enumerate(seq):
    d.press(key,1,50); d.G[1].shot('/tmp/fixb/shots/pr_%02d.png'%k)
