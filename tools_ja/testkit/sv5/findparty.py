from boot import *
import struct
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/n6.ss'); g.run(2)
ram=g.read(0x2000000,0x40000,tmp='/tmp/sv5/_r.bin')
for o in range(0,0x40000-100,4):
    pid,otid=struct.unpack_from('<II',ram,o)
    if pid==0 and otid==0: continue
    flags=ram[o+0x13]
    if not flags&2: continue
    k=pid^otid
    w=[struct.unpack_from('<I',ram,o+0x20+4*i)[0]^k for i in range(12)]
    cs=sum((x&0xffff)+(x>>16) for x in w)&0xffff
    if cs==struct.unpack_from('<H',ram,o+0x1c)[0]: print(hex(0x2000000+o))
