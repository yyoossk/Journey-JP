from boot import *
g2=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g2.load_state('/tmp/sv5/pre5.ss')
g2.bp(0x1, 40000+9661, '/tmp/sv5/_b.txt')
print([hex(int(g2.cmd('reg',i),16)) for i in range(16)])
