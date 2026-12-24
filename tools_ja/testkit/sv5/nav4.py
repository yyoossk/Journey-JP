from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state(sys.argv[1]); g.run(5)
st=g.r32(0x30054E0)
if sys.argv[2]=='up': g.press('UP'); g.run(40)
key=sys.argv[3]; n=int(sys.argv[4]); seq=[]
shots=set(int(x) for x in sys.argv[5].split(',')) if len(sys.argv)>5 else set()
for i in range(n):
    g.press(key); g.run(70); seq.append(g.r8(st))
    if i in shots: g.shot('/tmp/sv5/nv%d.png'%i)
print(seq); g.save_state('/tmp/sv5/nav.ss')
