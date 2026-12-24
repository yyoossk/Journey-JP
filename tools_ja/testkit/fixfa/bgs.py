import sys,struct; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
for b in range(4):
    cnt=g.r16(0x4000008+2*b); sb=(cnt>>8)&0x1F; cb=(cnt>>2)&3
    sz=0x800*(1+((cnt>>14)&3 in (1,2))+ (3 if (cnt>>14)&3==3 else 0))
    m=g.rd(0x6000000+sb*0x800,0x1000)
    used=set(struct.unpack_from('<H',m,2*i)[0]&0x3FF for i in range(0x800))
    print(b,hex(cnt),'cb',cb,'sb',hex(sb), 'uses 166-16f:',[hex(x) for x in sorted(used) if 0x166<=x<=0x16f])
print('dispcnt',hex(g.r16(0x4000000)))
