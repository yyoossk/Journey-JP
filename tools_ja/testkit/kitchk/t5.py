from k import *
import struct
m=F.M('home',('e5',),'t5')
m.run(120); fs=[]
m.script(b'\xB6'+struct.pack('<HBHHBH',16,30,0,0,0,0)+b'\xB7',press=True)
m.run(60); fs+=m.keys('A W30 W400 A W60 A W200 A W60 . S W40 . S W40 . B W40 B W40')
sheet([x[0] for x in fs],'/tmp/kitchk/t5.png',3)
m2=F.M('home',('e5',),'t5b'); m2.run(120); fs=[]
fs+=m2.keys('S W40 D W20 A W90 A W40 A W90')
for i in range(6):
    fs+=m2.keys('. D W40')
sheet([x[0] for x in fs],'/tmp/kitchk/t5b.png',3)
