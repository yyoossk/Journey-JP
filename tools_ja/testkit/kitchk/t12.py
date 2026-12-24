from k import *
m=F.M('home',('e5',),'t12'); m.run(1500); fs=[]
fs+=m.keys('S W40 D W20 A W90 Rb W120 . A W60 . B W60 B W90 . Lb W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t12.png',4)
