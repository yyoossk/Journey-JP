import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('t/lb2.ss'); g.run(2)
for a in (0x2002de4,0x201a3b0,0x201abbc,0x20315b8):
    if g.r16(a)==0x291: g.w16(a,98)
pre=sys.argv[2]
seq=['w5','r','w120','right','w60','right','w60','s:p1','a','w60','s:p2']
for k in seq:
    if k.startswith('w'): g.run(int(k[1:])); continue
    if k.startswith('s:'): g.shot(pre+k[2:]+'.png'); continue
    g.press(k,6,20); g.run(40)
