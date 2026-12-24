from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pre5.ss')
tot=0
for k in range(2000):
    g.bp(0x1, 20000, '/tmp/sv5/_b.txt'); tot+=20000
    if g.r32(0x30054DC)==0:
        print('changed by',tot); break
g2=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g2.load_state('/tmp/sv5/pre5.ss')
g2.bp(0x1, tot-20000, '/tmp/sv5/_b.txt')
for k in range(20000):
    pc=g2.pc()
    g2.bp(0x1,1,'/tmp/sv5/_b.txt')
    if g2.r32(0x30054DC)==0:
        print('step',k,'pc before',hex(pc),'now',hex(g2.pc())); break
