import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G(sys.argv[1],'team'); g.run(300); g.keys('S A w120 A w120 R w60')
p=g.r32(0x20360C4); print(hex(p))
g.watch(p+0x11E2,p+0x11E4)
g.press('right',6,10); g.run(60)
g.wlog('/tmp/fixfa/w2.txt'); print(open('/tmp/fixfa/w2.txt').read()[:3000])
print(g.r16(p+0x11E2))
