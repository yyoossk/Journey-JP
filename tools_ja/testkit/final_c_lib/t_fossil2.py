from f import *
m=M('fos1',('jp',),'fos2')
m.keys('B B W30')
m.warp(46,4,12,4,wait=60)
print(m.getvar('jp',0x406A)); m.setvar(0x406A,2)
for g in m.G.values(): g.press('up',3,10); g.run(4)
for i in range(14): m.keys('A W30 .')
m.flush('fossil2',3)
m.save('fos2')
