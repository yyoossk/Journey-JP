from f import *
m=M('ng1',('jp','e5'),'ng3')
for i in range(5): m.keys('Rb W40 .')
m.keys('A W40 . D W20 . A W40 .')
m.flush('ng3',2)
m.save('ng3')
