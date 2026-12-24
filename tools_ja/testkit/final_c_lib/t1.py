from f import *
m=M('e',('jp','e4','e5'),'t1')
setteam(m)
for f in range(0x820,0x828): m.setflag(f)
m.save('home')
m.warp(37,8,12,12)
print(m.loc())
fs=m.shot(); sheet([fs],SH+'/t1.png',1)
m.keys('S W30 .')
