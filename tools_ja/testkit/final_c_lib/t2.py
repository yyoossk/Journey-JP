from f import *
m=M('e',('jp','e5','e4'),'t2')
setteam(m)
for f in range(0x820,0x828): m.setflag(f)
m.run(30)
m.save('home')
m.keys('.')
m.flush('t2',1)
