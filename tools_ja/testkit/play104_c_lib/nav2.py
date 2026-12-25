import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, struct, collections, os
sys.path.insert(0,f'{JJP_TK}/play104_c_lib')
from d import *
OBJ=0x200495c; LAY=0x3002818
ROMD={}
def rd(g,a,n): return g.read(a,n,tmp=f'{JJP_SCR}/play104_c/_n%d_%d.bin'%(os.getpid(),id(g)))
def pos(g): return struct.unpack('<hh',rd(g,OBJ+0x10,4))
def layout(g):
    w,h,p=struct.unpack('<iiI',rd(g,LAY,12))
    m=rd(g,p,w*h*2); return w,h,[struct.unpack_from('<H',m,i*2)[0] for i in range(w*h)]
def objs(g):
    od=rd(g,OBJ,0x24*16); s=set()
    for o in range(0x24,len(od),0x24):
        if od[o]&1: s.add(struct.unpack_from('<hh',od,o+0x10))
    return s
def tele(D,grp,num,x,y):
    """マップ座標 x,y。家の中など出口のあるマップで使う（出口の行き先を書きかえる）"""
    for g,rom in zip(D.G,(EN,JP)):
        d=ROMD.setdefault(rom,open(rom,'rb').read())
        ev=g.r32(EVP)-0x8000000
        cnt=d[ev:ev+4]; ptrs=struct.unpack_from('<IIII',d,ev+4)
        nw=cnt[1]; wp=ptrs[1]-0x8000000
        warps=bytearray(d[wp:wp+8*nw])
        for i in range(nw): warps[8*i+6]=0x7F; warps[8*i+7]=0x7F
        FREE=0x0203FC00
        for i,b in enumerate(warps): g.w8(FREE+0x20+i,b)
        newev=bytes(cnt)+struct.pack('<IIII',ptrs[0],FREE+0x20,ptrs[2],ptrs[3])
        for i,b in enumerate(newev): g.w8(FREE+i,b)
        g.w32(EVP,FREE)
        sb=g.r32(SBP)
        for i,b in enumerate(struct.pack('<bbbbhh',grp,num,-1,0,x,y)): g.w8(sb+0x14+i,b)
def setflag(D,f,v=1):
    for g in D.G:
        sb=g.r32(SBP); a=sb+0x1270+f//8; b=g.r8(a)
        g.w8(a,(b|(1<<(f%8))) if v else (b&~(1<<(f%8))))
def getflag(g,f):
    sb=g.r32(SBP); return (g.r8(sb+0x1270+f//8)>>(f%8))&1
def setvar(D,v,val):
    for g in D.G:
        sb=g.r32(SBP); g.w16(sb+0x139C+2*(v-0x4000),val)
DIRS={(0,-1):'up',(0,1):'down',(-1,0):'left',(1,0):'right'}
def step(D,k,n=16):
    for g in D.G: g.hold(k)
    D.run(n)
    for g in D.G: g.hold('none')
    D.run(4)
GMAIN=0x3006a18
OWCB={}
def cb2(g): return g.r32(GMAIN+4)
def inbt(g): return g.r32(GMAIN+4)==0x808e799 or g.r32(GMAIN)==0x808ba5d
def in_ow(D):
    return all(cb2(g)==0x81c8ddd for g in D.G)
BATTLES=[0]
ONEHIT=[1]
HEAL=[1]
def battle(D,name=None,every=3,maxp=400):
    """戦闘中なら A を押し続ける（たまに画面をとる）。終わったら True"""
    BATTLES[0]+=1
    name=name or 'bt%03d'%BATTLES[0]
    ps=[]
    for i in range(maxp):
        D.press('a'); D.run(30)
        if i%every==0: ps.append(D.shot(name))
        if in_ow(D) and i>4:
            D.run(60)
            if in_ow(D): break
    D.run(60); ps.append(D.shot(name))
    sheet(ps,f'{JJP_SCR}/play104_c/shots/%s.png'%name)
    print('battle',name,len(ps))
    return ps
def unstick(D):
    if not in_ow(D): battle(D); return
    # 話しかけられている／!マーク：A を少し押す
    ps=[]
    for i in range(3):
        D.press('a'); D.run(40)
        if not in_ow(D): battle(D); return

def gstep(g,k,n=16):
    if n!=16:
        g.hold(k); g.run(n); g.hold('none'); g.run(4); return
    p0=pos(g); g.hold(k)
    for _ in range(12):
        g.run(2)
        if pos(g)!=p0: break
    g.hold('none'); g.run(10)
SHOTS={}
def gshot(g,i,name):
    SHOTS[name]=SHOTS.get(name,0)+1
    f='%s/%s_%03d_%s.png'%(OUT,name,SHOTS[name],'en' if i==0 else 'jp'); g.shot(f); return f
def gbattle(g,i,name,every=1,maxp=500):
    fs=[]
    for k in range(maxp):
        base=0x2002d4c
        for sl in ((0,2) if HEAL[0] else ()):
            b2=base+0x8c*sl
            if g.r16(b2) and g.r16(b2+0x2E):
                mh=g.r16(b2+0x2E)
                if g.r16(b2+0x2A)<mh: g.w16(b2+0x2A,mh)
                if g.r8(b2+0x25)<5: g.w8(b2+0x25,16)
        if True:
            mv=551 if (k//25)%2==0 else 557
            if g.r16(base+0xC)!=mv: g.w16(base+0xC,mv)
            if ONEHIT[0]:
                for e in (1,3):
                    if g.r16(base+0x8c*e+0x2A)>1: g.w16(base+0x8c*e+0x2A,1)
        if k%20==19: g.press('down',6,10); g.run(10)
        g.press('a',6,20); g.run(30)
        if k%every==0: fs.append(gshot(g,i,name))
        if cb2(g)==0x81c8ddd and k>4:
            g.run(60)
            if cb2(g)==0x81c8ddd: break
    g.run(60); fs.append(gshot(g,i,name)); return fs
def battle(D,name=None,every=3):
    BATTLES[0]+=1
    name=name or 'bt%03d'%BATTLES[0]
    r=[gbattle(g,i,name,every) if cb2(g)!=0x81c8ddd else [] for i,g in enumerate(D.G)]
    n=max(len(r[0]),len(r[1]))
    blank=f'{JJP_SCR}/play104_c/blank.png'
    if not os.path.exists(blank): Image.new('RGB',(240,160)).save(blank)
    ps=[(r[0][k] if k<len(r[0]) else blank, r[1][k] if k<len(r[1]) else blank) for k in range(n)]
    if ps: sheet(ps,f'{JJP_SCR}/play104_c/shots/%s.png'%name)
    print('battle',name,len(r[0]),len(r[1]))
    return ps

BT={0:[],1:[]}   # 戦闘ごとの画面（版ごと）
def gbt(g,i):
    n=len(BT[i]); name='bt%s%02d'%('ab'[i],n)
    BT[i].append(gbattle(g,i,name))
def battles_sheet(name):
    blank=f'{JJP_SCR}/play104_c/blank.png'
    if not os.path.exists(blank): Image.new('RGB',(240,160)).save(blank)
    out=[]
    for k in range(max(len(BT[0]),len(BT[1]))):
        a=BT[0][k] if k<len(BT[0]) else []; b=BT[1][k] if k<len(BT[1]) else []
        ps=[(a[j] if j<len(a) else blank, b[j] if j<len(b) else blank) for j in range(max(len(a),len(b)))]
        f=f'{JJP_SCR}/play104_c/shots/%s_b%02d.png'%(name,k); sheet(ps,f); out.append(f)
    BT[0].clear(); BT[1].clear()
    return out
def gmove(g,i,k,target,tries=5):
    for t in range(tries):
        gstep(g,k)
        for _ in range(30):
            if pos(g)==target: return True
            g.run(4)
        if inbt(g): gbt(g,i); continue
        for _ in range(2):
            g.press('b',6,20); g.run(40)
            if inbt(g): gbt(g,i); break
        if pos(g)==target: return True
    return pos(g)==target
def gnav(g,i,goal,maxit=500):
    blocked=set(); fails=collections.Counter()
    def isgoal(c,w,h):
        if isinstance(goal,str):
            return {'N':c[1]==7,'S':c[1]==h-8,'W':c[0]==7,'E':c[0]==w-8}[goal]
        return c==tuple(goal)
    for it in range(maxit):
        if inbt(g): gbt(g,i)
        w,h,M=layout(g); x,y=pos(g)
        if isgoal((x,y),w,h):
            if isinstance(goal,str):
                gstep(g,{'N':'up','S':'down','W':'left','E':'right'}[goal],60); g.run(80)
            return True
        ob=objs(g); ob.discard((x,y))
        def bfs(ob):
            prev={(x,y):None}; q=collections.deque([(x,y)])
            while q:
                c=q.popleft()
                if isgoal(c,w,h): return c,prev
                for dx,dy in DIRS:
                    n=(c[0]+dx,c[1]+dy)
                    if not(0<=n[0]<w and 0<=n[1]<h) or n in prev or (c,n) in blocked: continue
                    if M[n[1]*w+n[0]]&0x0C00 or (n in ob and not isgoal(n,w,h)): continue
                    prev[n]=c; q.append(n)
            return None,prev
        end,prev=bfs(ob)
        if not end: end,prev=bfs(set())
        if not end: print('no path',i,x,y); return False
        path=[end]
        while prev[path[-1]]!=(x,y): path.append(prev[path[-1]])
        n=path[-1]; k=DIRS[(n[0]-x,n[1]-y)]
        if not gmove(g,i,k,n):
            if pos(g)==(x,y):
                fails[((x,y),n)]+=1
                if fails[((x,y),n)]>=2: blocked.add(((x,y),n))
    return False
def noclip(D):
    for gg in D.G:
        w_,h_,p_=struct.unpack('<iiI',rd(gg,LAY,12)); blk=rd(gg,p_,w_*h_*2)
        for i in range(w_*h_):
            v=struct.unpack_from('<H',blk,2*i)[0]
            if v&0xC00: gg.w8(p_+2*i+1,(v>>8)&~0x0C)
def goto(D,goal,maxit=500):
    r=[gnav(g,i,goal,maxit) for i,g in enumerate(D.G)]
    if pos(D.G[0])!=pos(D.G[1]) or D.loc()[0][:2]!=D.loc()[1][:2]: print('DESYNC',D.loc())
    return all(r)
def warp_home(D,grp,num,x,y,home=f'{JJP_SCR}/play104_c/ss/home'):
    D.load(home)
    tele(D,grp,num,x,y)
    for k,n in (('down',16),('down',16),('down',16),('left',16),('left',16),('down',40)): step(D,k,n)
    D.run(300)
ATTR={}
def attrs(g):
    L=g.r32(0x2005298); _,_,_,_,p,s=struct.unpack('<6I',rd(g,L,24))
    key=(p,s)
    if key in ATTR: return ATTR[key]
    d=ROMD.setdefault(EN,open(EN,'rb').read())
    a=[]
    for ts,n in ((p,640),(s,1024)):
        ap=struct.unpack_from('<I',d,ts-0x8000000+0x10)[0]-0x8000000
        a+=list(struct.unpack_from('<%dH'%n,d,ap))
    ATTR[key]=a; return a
WATER={0x10,0x11,0x12,0x14,0x15,0x19,0x1A,0x1B}
def showmap(g):
    w,h,M=layout(g); A=attrs(g); px,py=pos(g); ob=objs(g)
    for y in range(7,h-7):
        r=''
        for x in range(7,w-7):
            v=M[y*w+x]; b=A[v&0x3FF]&0xFF
            r+= '@' if (x,y)==(px,py) else 'o' if (x,y) in ob else '#' if v&0xC00 else '~' if b in WATER else '.' if b==0 else '%x'%(b%16)
        print('%2d'%(y-7),r)
def face_talk(D,k,n=10,name='talk',wait=40):
    """向きを変えて A で話す。画面を n 回とる"""
    for g in D.G: g.hold(k); g.run(3); g.hold('none'); g.run(10)
    ps=[]
    for _ in range(n):
        D.press('a'); D.run(wait); ps.append(D.shot(name))
    return ps

def talkfight(D,k,name,pre=6,wait=50):
    """話しかけて（戦闘になれば戦い）、前後の画面を並べる"""
    ps=face_talk(D,k,pre,name,wait)
    for i,g in enumerate(D.G):
        if not inbt(g):
            for _ in range(20):
                g.press('a',6,20); g.run(40)
                if inbt(g): break
        if inbt(g): gbt(g,i)
    post=[]
    for _ in range(10):
        D.press('a'); D.run(50); post.append(D.shot(name+'post'))
    sh2(ps,name); sh2(post,name+'post')
    return battles_sheet(name)
def sh2(ps,name): sheet(ps,f'{JJP_SCR}/play104_c/shots/%s.png'%name)
def warps(g,rom=EN):
    d=ROMD.setdefault(rom,open(rom,'rb').read())
    ev=g.r32(EVP)-0x8000000
    if not (0<=ev<len(d)): return []
    cnt=d[ev:ev+4]; ptrs=struct.unpack_from('<IIII',d,ev+4)
    wp=ptrs[1]-0x8000000
    return [struct.unpack_from('<hhBBBB',d,wp+8*i) for i in range(cnt[1])]
def go_up_until_map(D,maxn=8):
    l0=D.loc()[0][:2]
    for _ in range(maxn):
        for g in D.G: gstep(g,'up')
        D.run(30)
        if D.loc()[0][:2]!=l0: D.run(200); return True
    return False
def clear(D,n=6):
    for _ in range(n): D.press('b'); D.run(30)
    D.run(60)
def evlist(g,rom=EN):
    d=ROMD.setdefault(rom,open(rom,'rb').read())
    ev=g.r32(EVP)-0x8000000
    n=d[ev:ev+4]; L=[struct.unpack_from('<I',d,ev+4+4*k)[0]-0x8000000 for k in range(4)]
    ob={}; bg=[]
    for k in range(n[0]):
        b=d[L[0]+24*k:L[0]+24*k+24]
        ob[b[0]]=dict(gfx=b[1],x=struct.unpack_from('<h',b,4)[0],y=struct.unpack_from('<h',b,6)[0],script=struct.unpack_from('<I',b,16)[0],ttype=b[12])
    for k in range(n[3]):
        b=d[L[3]+12*k:L[3]+12*k+12]
        bg.append(dict(x=struct.unpack_from('<h',b,0)[0],y=struct.unpack_from('<h',b,2)[0],kind=b[5],arg=struct.unpack_from('<I',b,8)[0]))
    return ob,bg
def liveobjs(g):
    od=rd(g,OBJ,0x24*16); r={}
    for o in range(0,len(od),0x24):
        if od[o]&1 and od[o+8]!=0xff: r[od[o+8]]=struct.unpack_from('<hh',od,o+0x10)
    return r
def talk_at(D,tx,ty,name,n=8,wait=45):
    """(tx,ty)（nav 座標）の人・看板の隣まで歩いて話す"""
    g=D.G[0]; w,h,M=layout(g)
    best=None
    for (dx,dy),k in DIRS.items():
        sx,sy=tx-dx,ty-dy
        if 0<=sx<w and 0<=sy<h and not M[sy*w+sx]&0xC00:
            if best is None or abs(sx-pos(g)[0])+abs(sy-pos(g)[1])<best[0]: best=(abs(sx-pos(g)[0])+abs(sy-pos(g)[1]),(sx,sy),k)
    if not best: return None
    if not goto(D,best[1],maxit=80): return None
    ps=[]
    for i,gg in enumerate(D.G):
        gg.hold(best[2]); gg.run(3); gg.hold('none'); gg.run(8)
    for j in range(n):
        D.press('a'); D.run(wait); ps.append(D.shot(name))
        for i,gg in enumerate(D.G):
            if inbt(gg): gbt(gg,i)
    clear(D,4)
    return ps
def sweep(D,name,skip=(),n=8,signs=True):
    g=D.G[0]; ob,bg=evlist(g); live=liveobjs(g); allps=[]
    for lid,(x,y) in sorted(live.items()):
        t=ob.get(lid)
        if not t or not t['script'] or lid in skip: continue
        live2=liveobjs(g); 
        if lid not in live2: continue
        x,y=live2[lid]
        print('npc',lid,(x-7,y-7),hex(t['script']),flush=True)
        ps=talk_at(D,x,y,'%s_n%02d'%(name,lid),n)
        if ps: allps+=ps; sh2(ps,'%s_n%02d'%(name,lid))
    if signs:
        for k,b in enumerate(bg):
            if b['kind']!=0: continue
            print('sign',(b['x'],b['y']),flush=True)
            ps=talk_at(D,b['x']+7,b['y']+7,'%s_s%02d'%(name,k),3)
            if ps: sh2(ps,'%s_s%02d'%(name,k))
    bs=battles_sheet(name)
    return bs

def healparty(D):
    for g in D.G:
        for i in range(6):
            m=g.r16(PARTYA+100*i+0x58)
            if m: g.w16(PARTYA+100*i+0x56,m)
PARTYA=0x2036130
def gapproach(g,i,tx,ty):
    w,h,M=layout(g); best=None; p=pos(g)
    for (dx,dy),k in DIRS.items():
        sx,sy=tx-dx,ty-dy
        if 0<=sx<w and 0<=sy<h and not M[sy*w+sx]&0xC00:
            dd=abs(sx-p[0])+abs(sy-p[1])
            if best is None or dd<best[0]: best=(dd,(sx,sy),k)
    if not best: return False
    if not gnav(g,i,best[1],maxit=80): return False
    g.hold(best[2]); g.run(3); g.hold('none'); g.run(8)
    return True
def talk_lid(D,lid,name,n=8,wait=45):
    for i,g in enumerate(D.G):
        for t in range(3):
            lo=liveobjs(g)
            if lid not in lo: break
            if not gapproach(g,i,*lo[lid]): continue
            if liveobjs(g).get(lid)==lo[lid]: break
    ps=[]
    for j in range(n):
        D.press('a'); D.run(wait); ps.append(D.shot(name))
        for i,gg in enumerate(D.G):
            if inbt(gg): gbt(gg,i)
    clear(D,4)
    return ps
def sweep(D,name,skip=(),n=8,signs=True):
    g=D.G[0]; ob,bg=evlist(g); live=liveobjs(g)
    for lid in sorted(live):
        t=ob.get(lid)
        if not t or not t['script'] or lid in skip: continue
        print('npc',lid,hex(t['script']),flush=True)
        ps=talk_lid(D,lid,'%s_n%02d'%(name,lid),n)
        if ps: sh2(ps,'%s_n%02d'%(name,lid))
    if signs:
        for k,b in enumerate(bg):
            if b['kind']!=0: continue
            ps=talk_at(D,b['x']+7,b['y']+7,'%s_s%02d'%(name,k),3)
            if ps: sh2(ps,'%s_s%02d'%(name,k))
    return battles_sheet(name)
