import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct, collections
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
JP=os.environ.get('ROM',f'{JJP_SCR}/colon/base.gba')
SBP=0x30054DC; SB2P=0x30054D8; MAPH=0x2005298; LAY=0x3002818; OBJ=0x200495c; CB2=0x3006a1c; CB2_OW=0x81c8ddd
SCR=0x0203E800
D2={(0,-1):'up',(0,1):'down',(-1,0):'left',(1,0):'right'}
ROMD=open(JP,'rb').read()
def u32(o): return struct.unpack_from('<I',ROMD,o)[0]
class J:
    def __init__(self, st=None, rom=JP, out=f'{JJP_SCR}/colon/s', sav=None):
        self.g=GBA(rom,sav=sav); self.out=out; self.n=0
        if st: self.g.load_state(st)
        self.onstuck=None
        self.g.hold('none'); self.tmp=f'{JJP_SCR}/colon/_t%d_%d.bin'%(os.getpid(),id(self))
    def rd(self,a,n): return self.g.read(a,n,tmp=self.tmp)
    def sb1(self): return self.g.r32(SBP)
    def loc(self):
        b=self.rd(self.sb1(),6); x,y=struct.unpack_from('<hh',b,0); return (b[4],b[5],x,y)
    def pos(self): return struct.unpack('<hh',self.rd(self.sb1(),4))
    def ow(self): g=self.g; return g.r32(CB2)==CB2_OW and g.r8(0x3002009)==2 and g.r8(0x3002008)==0
    def run(self,n): self.g.run(n)
    def save(self,p): self.g.save_state(p)
    def load(self,p): self.g.load_state(p); self.g.hold('none')
    def press(self,k,wait=40): self.g.press(k,6,20); self.g.run(wait)
    def shot(self,name):
        self.n+=1; f='%s/%s.png'%(self.out,name); self.g.shot(f); return f
    def script(self,b):
        for i,x in enumerate(b): self.g.w8(SCR+i,x)
        self.g.call(0x0822711D,SCR)
    def warp(self,grp,num,x,y,wait=150):
        self.script(bytes([0x39,grp,num,0xFF])+struct.pack('<hh',x,y)+b'\x02')
        self.g.run(wait)
    def setflag(self,f,on=True):
        a=self.sb1()+0x1270+f//8; v=self.g.r8(a)
        self.g.w8(a,(v|(1<<(f%8))) if on else (v&~(1<<(f%8))))
    def getflag(self,f): return (self.g.r8(self.sb1()+0x1270+f//8)>>(f%8))&1
    def setvar(self,v,val): self.g.w16(self.sb1()+0x139C+2*(v-0x4000),val)
    def getvar(self,v): return self.g.r16(self.sb1()+0x139C+2*(v-0x4000))
    def layout(self):
        w,h,p=struct.unpack('<iiI',self.rd(LAY,12)); m=self.rd(p,w*h*2)
        return w,h,[struct.unpack_from('<H',m,k*2)[0] for k in range(w*h)]
    def objs(self):
        od=self.rd(OBJ,0x24*16); s={}
        for i,o in enumerate(range(0,len(od),0x24)):
            if od[o]&1 and od[o+8] not in (0xff,0xfe):
                x,y=struct.unpack_from('<hh',od,o+0x10); s[(x-7,y-7)]=od[o+8]
        return s
    def events(self):
        ev=self.g.r32(MAPH+4)-0x8000000
        n=ROMD[ev:ev+4]; p=[u32(ev+4+4*k)-0x8000000 for k in range(4)]
        obj=[struct.unpack_from('<BBBBhhBBBBHHIH',ROMD,p[0]+24*i) for i in range(n[0])]
        warps=[struct.unpack_from('<hhBBBB',ROMD,p[1]+8*i) for i in range(n[1])]
        bgs=[struct.unpack_from('<hhBBHI',ROMD,p[3]+12*i) for i in range(n[3])]
        return obj,warps,bgs
    def step(self,d):
        g=self.g; p0=self.pos(); g.hold(d)
        for _ in range(24):
            g.run(2)
            if self.pos()!=p0 or not self.ow(): break
        g.hold('none'); g.run(16)
    def face(self,d): self.g.hold(d); self.g.run(3); self.g.hold('none'); self.g.run(10)
    def walkto(self,goal,noclip=False,adj=False):
        blocked=set(); fails=collections.Counter()
        for it in range(300):
            if not self.ow():
                for _w in range(10):
                    if self.ow(): break
                    self.g.run(30)
            if not self.ow():
                if self.onstuck: self.onstuck()
                if not self.ow(): return 'notow'
            x,y=self.pos()
            if (x,y)==goal or (adj and abs(x-goal[0])+abs(y-goal[1])==1): return 'ok'
            w,h,M=self.layout(); ob=set(self.objs()); ob.discard((x,y))
            prev={(x,y):None}; q=collections.deque([(x,y)]); found=None
            while q:
                c=q.popleft()
                if c==goal or (adj and abs(c[0]-goal[0])+abs(c[1]-goal[1])==1 and c!=goal): found=c; break
                for dx,dy in D2:
                    nn=(c[0]+dx,c[1]+dy)
                    if nn in prev or (c,nn) in blocked or not (0<=nn[0]<w-14 and 0<=nn[1]<h-14): continue
                    mv=M[(nn[1]+7)*w+nn[0]+7]
                    if ((mv&0xC00) and not noclip) or nn in ob: continue
                    prev[nn]=c; q.append(nn)
            if found is None: return 'nopath %s'%((x,y),)
            nn=found
            if nn==(x,y): return 'ok'
            while prev[nn]!=(x,y): nn=prev[nn]
            self.step(D2[(nn[0]-x,nn[1]-y)])
            if self.pos()==(x,y):
                fails[((x,y),nn)]+=1
                if fails[((x,y),nn)]>=3: blocked.add(((x,y),nn))
        return 'timeout'
    def talkto(self,t,name,n=8,wait=45,keys=None):
        """t=(x,y) の人の となりへ行き、向いて A。画面を n 枚"""
        r=self.walkto(t,adj=True)
        x,y=self.pos(); d=D2.get((t[0]-x,t[1]-y))
        fs=[]
        if d is None: return r,fs
        self.face(d)
        for i in range(n):
            k=(keys[i] if keys and i<len(keys) else 'a')
            self.press(k,wait); fs.append(self.shot('%s_%02d'%(name,i)))
            if self.ow() and i>0: break
        return r,fs
    def close(self): self.g.close()
def sheet(fs,out,c=6):
    if not fs: return
    c=min(c,len(fs)); im=Image.new('RGB',(240*c,160*((len(fs)+c-1)//c)))
    for i,f in enumerate(fs): im.paste(Image.open(f).convert('RGB'),((i%c)*240,(i//c)*160))
    im.save(out)
def _groups():
    sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
    from fr_align import find_map_groups
    T,k=find_map_groups(ROMD)
    return T
def map_warps(grp,num):
    T=_groups(); g=u32(T+4*(grp-34))-0x8000000; h=u32(g+4*num)-0x8000000
    ev=u32(h+4)-0x8000000; n=ROMD[ev:ev+4]; p=u32(ev+8)-0x8000000
    return [struct.unpack_from('<hhBBBB',ROMD,p+8*i) for i in range(n[1])]
def cheat(j):
    g=j.g
    if g.r32(CB2)!=0x808e799: return False
    base=0x2002d4c
    for sl in (0,2):
        b2=base+0x8c*sl
        if g.r16(b2) and g.r16(b2+0x2E):
            mh=g.r16(b2+0x2E)
            if g.r16(b2+0x2A)<mh: g.w16(b2+0x2A,mh)
            if g.r8(b2+0x25)<5: g.w8(b2+0x25,16)
    for i in range(6):
        pa=0x2036130+100*i
        mh=g.r16(pa+0x58)
        if mh and g.r16(pa+0x56)<mh: g.w16(pa+0x56,mh)
    for e in (1,3):
        if g.r16(base+0x8c*e+0x2A)>1: g.w16(base+0x8c*e+0x2A,1)
    return True
def money(j,v=None):
    s1=j.sb1(); k=j.g.r32(j.g.r32(SB2P)+0xAC)
    if v is not None: j.g.w32(s1+0x490,v^k)
    return j.g.r32(s1+0x490)^k
def coins(j,v=None):
    s1=j.sb1(); k=j.g.r32(j.g.r32(SB2P)+0xAC)&0xffff
    if v is not None: j.g.w16(s1+0x494,v^k)
    return j.g.r16(s1+0x494)^k
def additem(j,item,n=1):
    j.script(bytes([0x44])+struct.pack('<HH',item,n)+b'\x02'); j.run(60)

def first_obj(grp,num):
    T=_groups(); g=u32(T+4*(grp-34))-0x8000000; h=u32(g+4*num)-0x8000000
    ev=u32(h+4)-0x8000000; p=u32(ev+4)-0x8000000
    return struct.unpack_from('<hh',ROMD,p+4)
