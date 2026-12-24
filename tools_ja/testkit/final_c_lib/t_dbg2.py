from f import *
m=M('home2',('jp',),'dbg2')
wild(m,18,90); m.run(500)
g=m.G['jp']; b=V['jp']['bmons']
print(m.rd('jp',b,0x50).hex())
