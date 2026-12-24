# python3 sq.py rom in.ss out.ss name "tokens"   tokens: a b s(start) se u d l r R L wN  .=shot  xN repeat prefix e.g. a*5
import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,ins,outs,name,toks=sys.argv[1:6]
g=GBA(rom); g.load_state(ins); g.hold('none')
K={'a':'a','b':'b','s':'start','se':'select','u':'up','d':'down','l':'left','r':'right','R':'r','L':'l'}
n=0
for t in toks.split():
    rep=1
    if '*' in t: t,rep=t.split('*'); rep=int(rep)
    for _ in range(rep):
        if t=='.':
            g.shot('/tmp/fixfb_w/s/%s_%02d.png'%(name,n)); n+=1
        elif t[0]=='w': g.run(int(t[1:]))
        elif t[0]=='h':  # hDIR:frames
            k,f=t[1:].split(':'); g.hold(K[k]); g.run(int(f)); g.hold('none'); g.run(8)
        else: g.press(K[t],6,20); g.run(30)
g.save_state(outs); print('shots',n)
