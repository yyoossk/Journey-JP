from f import *
m=M('home2',('jp',),'ep'); g=m.G['jp']
setteam(m,[(6,[150,0,0,0],0)]); m.keys('W30')
wild(m,18,90); m.run(500)
b=V['jp']['bmons']; p=g.r32(b+0x8c+0x4C); print(hex(p))
d=m.rd('jp',0x02000000,0x40000)
i=-1
while True:
    i=d.find(struct.pack('<I',p),i+1)
    if i<0: break
    print(hex(0x02000000+i))
