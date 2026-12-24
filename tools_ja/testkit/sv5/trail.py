from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pre5.ss')
# run until 22nd hit of 0x81FED8A
hits=0;steps=0
while hits<22:
    n=g.bp(0x81FED8A, 1, '/tmp/sv5/_b.txt'); steps+=1
    if g.pc()==0x81FED8A: hits+=1
print('steps',steps)
trail=[]
for k in range(12000):
    pc=g.pc(); trail.append(pc)
    if pc<0x8000000 and pc not in range(0x3000000,0x3008000): break
    g.bp(0x1,1,'/tmp/sv5/_b.txt')
# compress
out=[];last=None
for p in trail:
    if last is None or not (0<=p-last<=4): out.append(p)
    last=p
print(len(trail)); print(' '.join(hex(x) for x in out[:120]))
