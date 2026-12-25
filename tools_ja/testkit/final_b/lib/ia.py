# python3 ia.py in.ss out.ss name "tokens"
# tokens: a b s se u d l r R L  wN  .  hDIR:frames  W:g,n,x,y  G:x,y(walk)  T:x,y(talk: walk adj + face)  I:item,n  M:money C:coins F:flag V:var,val  K(cheat battle)  A:n (n times a with shots)
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import *
ins,outs,name,toks=sys.argv[1:5]
j=J(ins,out=f'{JJP_SCR}/final_b/ft'); j.setvar(0x4020,30000)
K={'a':'a','b':'b','s':'start','se':'select','u':'up','d':'down','l':'left','r':'right','R':'r','L':'l'}
n=0; fs=[]
def shot():
    global n
    fs.append(j.shot('%s_%02d'%(name,n))); n+=1
for t in toks.split():
    rep=1
    if '*' in t and ':' not in t: t,rep=t.split('*'); rep=int(rep)
    for _ in range(rep):
        if t=='.': shot()
        elif t[0]=='w' and t[1:].isdigit(): j.run(int(t[1:]))
        elif t[0]=='h' and ':' in t:
            k,f=t[1:].split(':'); j.g.hold(K[k]); j.run(int(f)); j.g.hold('none'); j.run(8)
        elif t.startswith('W:'): j.warp(*map(int,t[2:].split(',')))
        elif t.startswith('G:'): print('walk',j.walkto(tuple(map(int,t[2:].split(',')))),j.pos())
        elif t.startswith('T:'):
            tx,ty=map(int,t[2:].split(',')); r=j.walkto((tx,ty),adj=True); x,y=j.pos(); d=D2.get((tx-x,ty-y))
            print('talk',r,j.pos(),d)
            if d: j.face(d)
        elif t.startswith('I:'): additem(j,*map(int,t[2:].split(',')))
        elif t.startswith('M:'): money(j,int(t[2:]))
        elif t.startswith('C:'): coins(j,int(t[2:]))
        elif t.startswith('F:'): j.setflag(int(t[2:],16))
        elif t.startswith('V:'): v,val=t[2:].split(','); j.setvar(int(v,16),int(val))
        elif t.startswith('A:'):
            for i in range(int(t[2:])):
                cheat(j); j.press('a',40); shot()
        elif t=='K': cheat(j)
        elif t=='P': print('pos',j.loc(),'ow',j.ow(),'coins',coins(j),'money',money(j))
        else: j.press(K[t],40)
j.save(outs); sheet(fs,f'{JJP_SCR}/final_b/ft/_%s.png'%name); print('shots',n)
