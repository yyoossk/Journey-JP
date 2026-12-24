from f import *
m=M('ngr',('jp','e5'),'ngs')
for i in range(12): m.keys('A*4 W20 .')
m.flush('ngs',4)
m.save('ngs')
