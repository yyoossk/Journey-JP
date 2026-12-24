from f import *
m=M('ngm0',('jp','e5'),'fdng')
m.run(30)
# go to first page
for i in range(6): m.keys('Lb W30')
for p in range(6):
    m.keys('W20 .')
    for i in range(14): m.keys('D W15 .')
    m.keys('Rb W40')
m.flush('fdng',4)
