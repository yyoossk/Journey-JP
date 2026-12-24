from boot import *
import sys,random
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
BUF=0x0203F800
g.call(S['SetBoxMonAt'], 0, 0, 0x2036130)
for kv in sys.argv[1:]:
    req,val=map(int,kv.split(':'))
    if req==16:
        random.seed(1)
        for i,c in enumerate([random.randint(0x01,0x50) for _ in range(10)]): g.w8(BUF+i,c)
    else: g.w32(BUF,val)
    g.call(S['SetBoxMonDataAt'], 0, 0, req, BUF)
g.call(0x82617c1, 2); g.run(200); g.shot('/tmp/sv5/tbx.png'); print(sys.argv[1:],'OK' if g.r32(0x3006A1C)==0x8261c31 else 'BAD '+hex(g.r32(0x3006A1C)))
