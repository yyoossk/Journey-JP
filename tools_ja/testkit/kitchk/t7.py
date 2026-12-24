from k import *
m=F.M('home',('e5',),'t7'); m.run(1500); fs=[]
fs+=m.keys('S W40 D W20 D W20 A W90 W900 .')
for i in range(9): fs+=m.keys('R W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t7.png',5)
