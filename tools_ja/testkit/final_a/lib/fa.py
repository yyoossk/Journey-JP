import sys,os,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
ROMS={'jp':'/tmp/jpfinal1.gba','en':'/home/claude/Journey-JP/roms/journey_v105.gba','e4':'/home/claude/Journey-JP/roms/journey_v104.gba'}
SS='/tmp/final_a/ss'; SH='/tmp/final_a/shots'
class G(GBA):
    def __init__(s,ver,state=None,sav=None):
        s.ver=ver; sp='/tmp/final_a/sav/%s_%d.sav'%(ver,os.getpid())
        if sav: open(sp,'wb').write(open(sav,'rb').read())
        elif os.path.exists(sp): os.remove(sp)
        GBA.__init__(s,ROMS[ver],sav=sp); s.savp=sp
        if state: s.load_state('%s/%s.%s.ss'%(SS,state,ver))
        s.k=0
    def rd(s,a,n): return s.read(a,n,tmp='/tmp/final_a/_d%d_%d.bin'%(os.getpid(),id(s)))
    def st(s,name): s.save_state('%s/%s.%s.ss'%(SS,name,s.ver))
    def sh(s,name):
        f='%s/%s_%s.png'%(SH,name,s.ver); s.shot(f); return f
    def pk(s,k,n=1,w=30):
        for _ in range(n): s.press(k,6,10); s.run(w)
    def keys(s,seq,w=30):
        for t in seq.split():
            n=1
            if '*' in t: t,n=t.split('*'); n=int(n)
            if t.startswith('w'): s.run(int(t[1:])); continue
            if t.startswith('h'):
                k,f=t[1:].split(':'); s.hold({'U':'up','D':'down','L':'left','R':'right'}[k]); s.run(int(f)); s.hold('none'); s.run(10); continue
            s.pk({'A':'a','B':'b','U':'up','D':'down','L':'left','R':'right','S':'start','E':'select','LB':'l','RB':'r'}.get(t,t),n,w)
def big(files,out,cols=2,scale=2):
    ims=[Image.open(f) for f in files]
    W,H=240*scale,160*scale
    rows=(len(ims)+cols-1)//cols
    o=Image.new('RGB',(W*cols+4*(cols-1),H*rows+4*(rows-1)),(255,0,255))
    for i,im in enumerate(ims):
        o.paste(im.resize((W,H),Image.NEAREST),((i%cols)*(W+4),(i//cols)*(H+4)))
    o.save(out); return out
