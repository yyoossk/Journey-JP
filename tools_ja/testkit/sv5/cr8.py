from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pcw_pre.ss')
hist=[]
for k in range(400000):
    pc=g.pc(); hist.append(pc)
    if not (0x8000000<=pc<0xA000000 or pc<0x4000 or 0x3000000<=pc<0x3008000):
        print('k',k); break
    g.bp(0x1,1,'/tmp/sv5/_b.txt')
out=[];last=None
for p in hist:
    if last is None or not (0<=p-last<=4): out.append(p)
    last=p
print(' '.join(hex(x) for x in out[-40:]))
