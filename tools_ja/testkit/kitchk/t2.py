from k import *
m=F.M('home',('e5',),'t2')
m.run(120); fs=[]
fs+=m.keys('S W40 D W20 A W90 . A W40 .')
fs+=m.keys('A W90 . Rb W30 . Rb W30 . A W30 . B W60 B W60 B W60 B W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t2.png',4)
m2=F.M('home',('e5',),'t2b'); m2.run(120); fs=[]
fs+=m2.keys('S W40 U W20 A W90 .')
for i in range(30):
    fs+=m2.keys('D W8 .')
fs+=m2.keys('Rb W30 .')
for i in range(30):
    fs+=m2.keys('D W8 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t2b.png',8)
