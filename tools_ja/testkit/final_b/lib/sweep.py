# python3 sweep.py in.ss name grp,num,x,y [skiplids] [--nosign] [--out out.ss]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,os; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import *
st,name,spec=sys.argv[1:4]
opts=sys.argv[4:]
skip=set()
for o in opts:
    if o.startswith('skip='): skip=set(int(x) for x in o[5:].split(',') if x)
out=f'{JJP_SCR}/final_b/sw/%s'%name; os.makedirs(out,exist_ok=True)
j=J(st,out=out)
if spec!='-':
    v=list(map(int,spec.split(',')))
    if len(v)==2: w0=map_warps(*v)[0]; v+= [w0[0],w0[1]]
    grp,num,x,y=v
    j.warp(grp,num,x,y,wait=200)
home=j.pos()
allf=[j.shot('arrive')]
o,w,b=j.events()
log=open(out+'/log.txt','w')
print('loc',j.loc(),'objs',len(o),'warps',len(w),'bgs',len(b),file=log,flush=True)
def talk_live(lid,ttl):
  for attempt in range(3):
    r=talk_once(lid,ttl)
    if not r.startswith('noadj'): return r
  return r
TPL={}
CHEAT='--nocheat' not in opts
EVN=[0]
def stuck():
    EVN[0]+=1; converse('ev%02d'%EVN[0])
    if not j.ow():
        for _ in range(40):
            j.press('b',30)
            if j.ow(): break
j.onstuck=stuck
if '--wild' not in opts: j.setvar(0x4020,30000)
def talk_once(lid,ttl):
    live={v:k for k,v in j.objs().items()}
    if lid not in live:
        tx,ty=TPL[lid]; j.walkto((tx,ty),adj=True)
        live={v:k for k,v in j.objs().items()}
    if lid not in live: return 'gone'
    t=live[lid]
    r=j.walkto(t,adj=True)
    live={v:k for k,v in j.objs().items()}; t=live.get(lid,t)
    x,y=j.pos(); d=D2.get((t[0]-x,t[1]-y))
    if d is None:
        for dx,dy in ((0,2),(0,-2),(2,0),(-2,0)):
            if j.walkto((t[0]+dx,t[1]+dy))=='ok':
                d=D2[(-dx//2,-dy//2)]; break
    if d is None: return 'noadj '+r
    j.face(d)
    return converse(ttl)
import hashlib
def converse(ttl,maxn=160):
    fs=[]; last=None
    for i in range(maxn):
        if CHEAT: cheat(j)
        if i%15==14 and j.g.r32(CB2)!=CB2_OW: j.press('down',10)
        j.press('a',45 if j.ow() or i<40 else 30)
        if i<40 or i%6==0:
            f=j.shot('%s_%02d'%(ttl,i)); h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
            if h==last: os.remove(f)
            else: fs.append(f); last=h
        if j.ow() and i>0:
            j.run(30)
            if j.ow(): break
    allf.extend(fs)
    if len(fs)>1: sheet(fs,'%s/%s.png'%(out,ttl))
    return 'talk %d'%len(fs)
for ob in o: TPL[ob[0]]=(ob[4],ob[5])
for ob in o:
    lid=ob[0]; scr=ob[12]
    if lid in skip or scr==0: continue
    r=talk_live(lid,'o%02d'%lid)
    print('obj',lid,'gfx',ob[1],'at',ob[4],ob[5],'->',r,j.loc(),file=log,flush=True)
    if not j.ow():
        for _ in range(60):
            j.press('b',30)
            if j.ow(): break
    if j.loc()[:2]!=(grp,num) if spec!='-' else False:
        print('left map',j.loc(),file=log,flush=True); break
if '--nosign' not in opts:
    for i,bg in enumerate(b):
        x,y,el,kind,_,p=bg
        if kind!=0: continue
        r=j.walkto((x,y+1))
        if r!='ok':
            r=j.walkto((x,y),adj=True)
        px,py=j.pos(); d=D2.get((x-px,y-py))
        if d is None: print('sign',i,(x,y),'unreach',r,file=log,flush=True); continue
        j.face(d); rr=converse('s%02d'%i,40)
        print('sign',i,(x,y),rr,file=log,flush=True)
        if not j.ow():
            for _ in range(20):
                j.press('b',30)
                if j.ow(): break
for o_ in opts:
    if o_.startswith('--out='): j.save(o_[6:])
j.save(out+'/end.ss')
print('done',name,file=log,flush=True)
