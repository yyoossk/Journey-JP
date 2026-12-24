# Survival Dojo の 特殊命令を スクリプトから じかに 呼んで、入れ物を 出す
from k import *
import struct
m = M('map_saf48_2', ('base',), 'dojo3')
sp = lambda n: b'\x25' + struct.pack('<H', n)
setv = lambda v, x: b'\x16' + struct.pack('<HH', v, x)
setptr = lambda val, addr: b'\x11' + bytes([val]) + struct.pack('<I', addr)
body = (setv(0x8008, 0) + sp(0x2A9) + setptr(1, 0x0203C2A0) + setptr(2, 0x0203C2A1) + setptr(3, 0x0203C2A2)
        + b'\x19' + struct.pack('<HH', 0x8004, 0x8008) + sp(0x2AB) + sp(0x2B2) + sp(0x2AC))
m.script(body)
m.run(120)
open('/tmp/kitf/dojo_ac.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.save('dojo_ac')
m.keys('.')
m.flush('dojo3', 2)
