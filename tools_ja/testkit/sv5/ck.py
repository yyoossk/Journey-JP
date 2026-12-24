from boot import *
import sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/x.sav'); g.load_state(sys.argv[1]); g.run(1)
for p in range(3): print(p, g.call(S['GetBoxMonDataAt'],0,p,0x12), g.call(S['GetBoxMonDataAt'],0,p,5))
ptr=int(g.call(S['GetBoxedMonPtr'],0,0).split()[0],16); print(hex(ptr), g.read(ptr,80,tmp='/tmp/sv5/_q.bin').hex())
m=0x203EEC0; print(g.read(m,0x20,tmp='/tmp/sv5/_q.bin').hex())
