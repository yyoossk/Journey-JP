from k import *
import struct
m=F.M('home',('e5',),'t11'); m.run(60)
t='e5'; g=m.G[t]
b=F.mkmon(m,t,0,150,[540,396,58,105],pers=3)
for i in range(0,100,4): g.w32(F.V[t]['party']+i, struct.unpack_from('<I',b,i)[0])
g.w8(F.V[t]['count'],1)
m.warp(37,0,8,16)
fs=[]
fs+=m.keys('. D W30 . A W60 . A W60 . A W90 . A W90 .')
fs+=m.keys('B W40 B W40 B W40 S W40 D W20 A W90 A W40 A W90 R W40 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t11.png',4)
