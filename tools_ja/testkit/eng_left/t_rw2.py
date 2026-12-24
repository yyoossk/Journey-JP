import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
st=sys.argv[1]; keys=sys.argv[2]
open('/tmp/engl/rw.txt','w').write('0923DF40 0923E0A0\n086FF1A0 086FF1D8\n09245A00 09245A60\n')
g=GBA('/tmp/eng.gba'); g.load_state(st); g.run(10)
g.rwatch('/tmp/engl/rw.txt')
for k in keys.split():
    if k.startswith('w'): g.run(int(k[1:]))
    else: g.press(k); g.run(10)
n=g.rlog('/tmp/engl/rlog.txt'); print('reads',n)
g.shot(sys.argv[3]); g.close()
