import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
ROMS={'jp':f'{JJP_SCR}/jpfinal1.gba','en':f'{JJP_ROOT}/roms/journey_v105.gba','e4':f'{JJP_ROOT}/roms/journey_v104.gba'}
SS=f'{JJP_SCR}/final_a/ss'; SH=f'{JJP_SCR}/final_a/shots'
class G(GBA):
    def __init__(s,ver,state=None,sav=None):
        s.ver=ver; sp=f'{JJP_SCR}/final_a/sav/%s_%d.sav'%(ver,os.getpid())
        if sav: open(sp,'wb').write(open(sav,'rb').read())
        elif os.path.exists(sp): os.remove(sp)
        GBA.__init__(s,ROMS[ver],sav=sp); s.savp=sp
        if state: s.load_state('%s/%s.%s.ss'%(SS,state,ver))
        s.k=0
    def rd(s,a,n): return s.read(a,n,tmp=f'{JJP_SCR}/final_a/_d%d_%d.bin'%(os.getpid(),id(s)))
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
