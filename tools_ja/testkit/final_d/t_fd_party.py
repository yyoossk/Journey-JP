from f import *
m=M('home',('jp','e5'),'fdpt')
m.run(60)
m.keys('S W60 . D W30 . A W90 . A W60 .')
for i in range(6): m.keys('D W20 .')
m.flush('fdpt',4)
