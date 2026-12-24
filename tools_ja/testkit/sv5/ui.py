from boot import *
import sys
# ui.py in.ss out.ss "KEY:n,KEY" shot.png [wait]
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/'+__import__('os').environ.get('SAV','tb.sav')); g.load_state(sys.argv[1]); g.run(2)
w=int(sys.argv[5]) if len(sys.argv)>5 else 50
for k in sys.argv[3].split(','):
    if not k: continue
    if k.startswith('CALL'):
        g.call(0x82617c1, int(k[4:])); g.run(200); continue
    n=1
    if ':' in k: k,n=k.split(':'); n=int(n)
    for _ in range(n): g.press(k); g.run(w)
g.run(30); g.shot(sys.argv[4]); g.save_state(sys.argv[2])
st=g.r32(0x30054E0); print('cur',g.r8(st))
g.close()
