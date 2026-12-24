from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state(sys.argv[1]); g.run(5)
key=sys.argv[2]; n=int(sys.argv[3])
st=g.r32(0x30054E0)
seq=[]
for i in range(n):
    g.press(key); g.run(60)
    seq.append(g.r8(st))
    if i in (12,13,14,20,21): g.shot('/tmp/sv5/nav%d.png'%i)
print(seq)
g.save_state(sys.argv[4])
