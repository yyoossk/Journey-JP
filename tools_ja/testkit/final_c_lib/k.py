# python3 k.py rom sav in.ss out.ss "keys" shotprefix
# keys: A B U D L R S(start) E(select) Lb Rb, W<n> wait, A*5 repeat, H<key><n> hold
import sys,os; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,sav,ins,outs,keys,pre=sys.argv[1:7]
KM={'A':'a','B':'b','U':'up','D':'down','L':'left','R':'right','S':'start','E':'select','Lb':'l','Rb':'r'}
tmp='/tmp/final_c/sav/_k%d.sav'%os.getpid()
open(tmp,'wb').write(open(sav,'rb').read()) if os.path.exists(sav) else None
g=GBA(rom,sav=tmp); g.load_state(ins); g.run(1)
i=0
for t in keys.split():
    shoot=t.endswith('.')
    t=t.rstrip('.')
    if t.startswith('W'): g.run(int(t[1:]))
    elif t.startswith('H'):
        k=t[1]; n=int(t[2:]); g.hold(KM[k]); g.run(n); g.hold('none'); g.run(10)
    elif t:
        n=1
        if '*' in t: t,n=t.split('*'); n=int(n)
        for _ in range(n): g.press(KM[t],6,20); g.run(30)
    if shoot or t=='' :
        i+=1; g.shot('%s_%02d.png'%(pre,i))
g.run(2); g.shot('%s.png'%pre)
g.save_state(outs)
print(hex(g.r32(0x3006A18+4)))
g.close()
