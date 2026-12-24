import sys, struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g = GBA('/home/claude/Journey-JP/roms/journey_v104.gba'); g.load_state('/tmp/v104/lor.ss'); g.run(5)
ew = g.read(0x2000000, 0x40000, tmp='/tmp/bagport/_d1.bin'); iw = g.read(0x3000000, 0x8000, tmp='/tmp/bagport/_d2.bin')
open('/tmp/bagport/ew.bin','wb').write(ew); open('/tmp/bagport/iw.bin','wb').write(iw)
g.close()
for i in range(0, len(ew)-8, 4):
    a, b = struct.unpack_from('<HH', ew, i)
    if a == 28:
        c, d = struct.unpack_from('<HH', ew, i+4)
        print(hex(0x2000000+i), a, hex(b), c, hex(d), ew[i-8:i+16].hex())
