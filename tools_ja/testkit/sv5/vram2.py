from boot import *
import struct,sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state(sys.argv[1]); g.run(1)
v=g.read(0x6000000,0x10000,tmp='/tmp/sv5/_v.bin')
m=struct.unpack_from('<1024H',v,26*0x800)
used=sorted(set(e&0x3ff for e in m))
print('BG1 tiles used:',[hex(x) for x in used][:80])
print('tile2f..3e data nonzero', [any(v[0x8000+t*32:0x8000+t*32+32]) for t in range(0x2f,0x3f)])
print('tiles 0x3f..0x60 nonzero', [hex(t) for t in range(0x3f,0x80) if any(v[0x8000+t*32:0x8000+t*32+32])])
m2=struct.unpack_from('<1024H',v,27*0x800)
print('BG2 uses', sorted(set(hex(e&0x3ff) for e in m2))[:60])
z=[t for t in range(0x60,0x400) if not any(v[0x8000+t*32:0x8000+t*32+32])]
print('zero tiles from 0x60:', len(z), [hex(t) for t in z[:20]], hex(z[-1]) if z else '')
nz=[t for t in range(0x60,0x400) if any(v[0x8000+t*32:0x8000+t*32+32])]
print('last nonzero', hex(nz[-1]) if nz else None, len(nz))
