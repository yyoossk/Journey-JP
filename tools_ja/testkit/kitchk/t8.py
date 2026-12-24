from k import *
m=F.M('home',('e5',),'t8'); m.run(1500); fs=[]
fs+=m.keys('S W40 A W120 . A W90 .')
for k in ['R','R','R','R','E','B','A']: fs+=m.keys(k+' W60 .')
fs+=m.keys('B W60 B W60 . E W60 . Lb W30 . Rb W30 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t8.png',5)
