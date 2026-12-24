from duo import *
d=Duo('vm1'); g=d.G[1]
def dump():
    return g.read(0x2000000,0x40000,tmp='/tmp/play104_b/_e.bin')+g.read(0x3000000,0x8000,tmp='/tmp/play104_b/_i.bin')
A1=dump()
for k in range(12): g.press('b',6,10); g.run(50)
g.shot('/tmp/play104_b/fc1.png')
F1=dump()
# talk to sailor again? walk up a few steps: free state
g.hold('up'); g.run(20); g.hold('none'); g.run(30)
F2=dump()
d.load('r6b'); F3=dump()
d.load('sf1'); F4=dump()
# dialog state 2: from Saffron sweep? use talk on sign: approach
d.load('r5'); approach(d,32,35,'up'); g.press('a',6,10); g.run(60); A2=dump()
g.press('b',6,10); g.run(60); A3=dump()
def addr(o): return 0x2000000+o if o<0x40000 else 0x3000000+o-0x40000
for o in range(len(A1)):
    if A1[o]==A2[o]==A3[o] and F1[o]==F2[o]==F3[o]==F4[o] and A1[o]!=F1[o]:
        print(hex(addr(o)),A1[o],F1[o])
