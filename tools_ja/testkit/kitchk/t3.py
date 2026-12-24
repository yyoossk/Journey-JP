from k import *
m=F.M('home',('e5',),'t3')
m.run(120); fs=[]
fs+=m.keys('S W40 D W20 A W90 A W40 A W90')
for k in ['R','R','A','A','A','R','A','R','E','L','L','L']:
    fs+=m.keys(k+' W40 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t3.png',4)
