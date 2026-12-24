from boot import *
import sys,random
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
BUF=0x0203F800
g.call(S['SetBoxMonAt'], 0, 0, 0x2036130)
req=int(sys.argv[1]); val=int(sys.argv[2])
if req==16:
    for i in range(10): g.w8(BUF+i,0x01+i*3)
else: g.w32(BUF,val)
if req>=0: g.call(S['SetBoxMonDataAt'], 0, 0, req, BUF)
g.call(0x82617c1, 2); g.run(200); g.shot('/tmp/sv5/tbx.png'); print(sys.argv[1:],hex(g.pc()))
