import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
# python3 walk.py rom in.ss out 'D60 L30 A B W60'
g=GBA(sys.argv[1]); g.load_state(sys.argv[2])
m={'U':'up','D':'down','L':'left','R':'right'}
for st in sys.argv[4].split():
    k=st[0]; n=int(st[1:] or 1)
    if k in m: g.hold(m[k]); g.run(n); g.hold('none'); g.run(6)
    elif k=='W': g.run(n)
    else:
        for _ in range(n): g.press({'A':'a','B':'b','S':'start','E':'select','r':'r','l':'l'}[k],6,24); g.run(20)
g.shot(sys.argv[3]+'.png'); g.save_state(sys.argv[3]+'.ss')
