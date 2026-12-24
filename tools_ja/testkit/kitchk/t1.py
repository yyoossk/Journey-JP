from k import *
m=F.M('home',('e5',),'t1')
m.run(120); fs=[]
fs+=m.keys('. Rb W90 .')   # R in field
fs+=m.keys('B W60 B W60 . Lb W90 .')
fs+=m.keys('B W60 B W60 . S W40 . E W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t1.png',4)
