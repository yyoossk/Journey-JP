from boot import *
import struct,random,shutil,sys
S={l.split()[0]:int(l.split()[1],16)+0x8000001 for l in open('/tmp/sv5/syms.txt')}
shutil.copy('/tmp/sv5/ngx.sav','/tmp/sv5/tb.sav')
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav',exe='/tmp/sv5/h/gbah'); g.load_state('/tmp/sv5/n6.ss'); g.run(5); print(g.cmd('until','81c8ddc',5000000))
SP=int(g.cmd('reg',13),16); M0=g.read(0x3007000,0x1000,tmp='/tmp/sv5/_m0.bin'); print('sp',hex(SP))
sb1=g.r32(0x30054DC); st=g.r32(0x30054E0)
party=0x2036130
BUF=0x0203F800
random.seed(1)
slots=eval(sys.argv[1])
REQ=[(19,'H',None),(20,'H',None),(21,'H',None),(33,'B',None),(36,'B',None),(48,'B',31),(49,'B',31),(53,'B',31),(39,'B',None),(47,'B',12),(45,'B',100),(55,'B',2),(74,'B',1),(90,'B',1),(99,'B',17)]
import os
if os.environ.get('RQ'): REQ=[x for x in REQ if x[0] in eval(os.environ['RQ'])]
NICK=os.environ.get('NICK','1')=='1'
exp={}
for (b,p) in slots:
    g.call(S['SetBoxMonAt'], b, p, party)
    nick=bytes([random.randint(0x01,0x50) for _ in range(10)])
    for i,c in enumerate(nick): g.w8(BUF+i,c)
    if NICK: g.call(S['SetBoxMonDataAt'], b, p, 16, BUF)
    for req,t,mx in REQ:
        v=random.randint(0, mx if mx is not None else (255 if t=='B' else 900))
        if req==19: v=random.randint(1,600)
        g.w32(BUF+0x20, v)
        g.call(S['SetBoxMonDataAt'], b, p, req, BUF+0x20)
    ptr=int(g.call(S['GetBoxedMonPtr'], b, p).split()[0],16)
    exp[(b,p)]=g.read(ptr,80,tmp='/tmp/sv5/_x.bin')
# 名前・かべがみ
for b in eval(sys.argv[2]):
    for i,c in enumerate(b'\x41\x42\x43'+bytes([0x01+b])+b'\xff'): g.w8(st+4+9*b+i,c)
    g.w8(st+0xCA+b, b%16)
names={b:g.read(st+4+9*b,9,tmp='/tmp/sv5/_n.bin') for b in range(22)}
walls=g.read(st+0xCA,22,tmp='/tmp/sv5/_w.bin')
import sys
M1=g.read(0x3007000,0x1000,tmp='/tmp/sv5/_m1.bin'); print('diff above sp',[hex(0x3007000+i) for i in range(0x1000) if M0[i]!=M1[i] and 0x3007000+i>=SP][:40]); print('sp now',g.cmd('reg',13))
print(g.cmd('trap', 20000000, '/tmp/sv5/trap.txt')); g.call(0x82617c1, 2); g.run(200); g.shot('/tmp/sv5/tbpre.png'); print('OK' if g.r32(0x3006A1C)==0x8261c31 else 'BAD '+hex(g.r32(0x3006A1C)))
