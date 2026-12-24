from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/w_pre.ss')
hist=[]
for k in range(600000):
    pc=g.pc(); hist.append(pc)
    sp=int(g.cmd('reg',13),16) if k%50==0 else 0x3007000
    if sp<0x3000000: break
    g.bp(0x1,1,'/tmp/sv5/_b.txt')
out=[];last=None
for p in hist:
    if last is None or not (0<=p-last<=4): out.append(p)
    last=p
o2=[x for x in out if x>=0x8000000]; print(' '.join(hex(x) for x in o2[-40:]))
