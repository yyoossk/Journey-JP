from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
b=int(sys.argv[1])
if b>=0: g.call(S['SetBoxMonAt'], b, 0, 0x2036130)
g.call(0x82617c1, 2); 
for i in range(10): g.run(20); print(hex(g.pc()), end=' ')
g.shot('/tmp/sv5/tpc.png'); g.save_state('/tmp/sv5/tpc.ss')
