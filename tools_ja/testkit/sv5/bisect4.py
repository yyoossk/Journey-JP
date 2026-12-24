from boot import *
import struct
g2=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g2.load_state('/tmp/sv5/pre5.ss')
g2.bp(0x1, 40000+9640, '/tmp/sv5/_b.txt')
for k in range(14):
    pc=g2.pc(); sp=int(g2.cmd('reg',13),16)
    st=g2.read(sp,24,tmp='/tmp/sv5/_s.bin')
    print(hex(pc),'sp',hex(sp),[hex(x) for x in struct.unpack('<6I',st)], 'lr',g2.cmd('reg',14))
    g2.bp(0x1,1,'/tmp/sv5/_b.txt')
