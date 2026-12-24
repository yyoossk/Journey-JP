from f import *
m=M('ngq',('jp','e5'),'ngr')
m.keys('U W10 R W10 . U W10 R W10 .')
m.keys('D W10 D W10 . A W40 .')
m.keys('A W60 .')
for i in range(6): m.keys('A W60 .')
m.flush('ngr',2)
m.save('ngr')
