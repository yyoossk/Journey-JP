from f import *
m=M('ngm0',('jp','e5'),'fdng2')
m.run(30)
for i in range(6): m.keys('Lb W30')
for i in range(4): m.keys('Rb W40')   # challenges page
m.keys('W20 .')
m.keys('D W15 D W15 .')               # evo limit
for i in range(3): m.keys('R W20 .')
m.keys('D W15 .')                     # type
for i in range(20): m.keys('R W20 .')
m.flush('fdng2',4)
# randomizer page GEN scope
m2=M('ngm0',('jp','e5'),'fdng3')
m2.run(30)
for i in range(6): m2.keys('Lb W30')
m2.keys('Rb W40 A W30 R W30 .')        # randomizer on
for i in range(6): m2.keys('D W15')
m2.keys('.')
for i in range(3): m2.keys('R W20 .')
m2.flush('fdng3',4)
