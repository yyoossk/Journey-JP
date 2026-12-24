from k import *
import struct
m = M('dojo_ac', ('base',), 'dojo4')
sp = lambda n: b'\x25' + struct.pack('<H', n)
m.script(sp(0x2AD) + b'\x27')
for i in range(6):
    m.run(100); m.keys('.')
open('/tmp/kitf/dojo_ad.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.save('dojo_inbattle')
m.flush('dojo4', 3)
