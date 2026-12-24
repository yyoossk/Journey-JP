from k import *
import struct
m=F.M('home',('e5',),'t4')
m.run(120); fs=[]
m.script(b'\xB6'+struct.pack('<HBHHBH',16,30,0,0,0,0)+b'\xB7',press=True)
m.run(60); fs+=m.keys('A W30 . W200 . W200 . A W60 . A W60 .')
fs+=m.keys('S W30 . E W30 . B W60 . Lb W60 . B W90 Rb W60 . W120 . A W60 .')
sheet([x[0] for x in fs],'/tmp/kitchk/t4.png',4)
