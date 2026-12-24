import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(2)
lo=0x2019418+0x16000; hi=0x2035518
g.watch(lo,hi)
mx=0
for i in range(int(sys.argv[3])):
    for k in sys.argv[4].split(','): g.press(k); g.run(30)
    g.wlog('/tmp/sv5/_hm.txt')
    for l in open('/tmp/sv5/_hm.txt'):
        p=l.split()
        a=int(p[1],16)
        if a>mx and int(p[0],16)>=0x8000000 and p[0] not in ('08001F1E','08001F18','08001F14','08001F10') and a<0x2035518: mx=a; pc=p[0]
print(hex(mx), hex(mx-0x2019418) if mx else 0, pc if mx else '')
g.shot('/tmp/sv5/hm.png')
