from k import *
m=F.M('home',('e5',),'t15'); m.run(60); fs=[]
m.warp(35,81,17,2,wait=400)
fs+=m.keys('. S W40 . B W40 S W40 D W20 A W90 A W40 . B W40 B W40 B W60')
# give party with Lugia knowing flash
F.setteam(m)
fs+=m.keys('S W40 D W20 A W90 D W20 D W20 D W20 A W40 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t15.png',4)
