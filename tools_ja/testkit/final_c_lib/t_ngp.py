from f import *
import sys
m=M('ngm0',('jp','e5'),'ngp')
for p in range(6):
    m.keys('.')
    for i in range(13): m.keys('D W10 .')
    m.keys('Rb W40')
m.save('ngp')
rows=m.rows
for p in range(0,len(rows),28): sheet(rows[p:p+28],SH+'/ngp_%d.png'%(p//28),cols=4)
print(len(rows))
