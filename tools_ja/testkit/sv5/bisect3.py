from boot import *
g2=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g2.load_state('/tmp/sv5/pre5.ss')
g2.bp(0x1, 40000, '/tmp/sv5/_b.txt')
hist=[]
for k in range(9661):
    pc=g2.pc(); hist.append(pc)
    if pc in (0x8000000,0x8000004) or (pc < 0x8000300 and pc>=0x8000000):
        print('k',k,'pc',hex(pc)); print('prev', [hex(x) for x in hist[-12:]]); 
        print([hex(int(g2.cmd('reg',i),16)) for i in range(16)]); break
    g2.bp(0x1,1,'/tmp/sv5/_b.txt')
