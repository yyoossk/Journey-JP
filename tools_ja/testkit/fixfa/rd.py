import sys; sys.path.insert(0,'/tmp/fixfa'); from fa import *
g=G('jp','menu0'); g.run(30); g.keys('D D D w30')
a=g.rd(0x2000000,0x40000); b3=g.rd(0x3000000,0x8000)
g.keys('R w30')
b=g.rd(0x2000000,0x40000); c3=g.rd(0x3000000,0x8000)
print([ (hex(0x2000000+i),a[i],b[i]) for i in range(len(a)) if a[i]!=b[i]][:40])
print([ (hex(0x3000000+i),b3[i],c3[i]) for i in range(len(b3)) if b3[i]!=c3[i]][:20])
