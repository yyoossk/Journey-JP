import sys,struct; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('jp','team'); g.run(300); g.keys('S D A w60 A w30 A w200')
for pg in range(5):
    cnt=g.r16(0x4000008); sb=(cnt>>8)&0x1F; cb=(cnt>>2)&3
    m=g.rd(0x6000000+sb*0x800,0x800)
    used=sorted(set(struct.unpack_from('<H',m,2*i)[0]&0x3FF for i in range(0x400)))
    hi=[x for x in used if 0x160<=x<0x180]
    print('page',pg,'bg0cnt',hex(cnt),'tiles 160-17f used:',[hex(x) for x in hi], 'max',hex(max(used)))
    g.keys('R w60')
