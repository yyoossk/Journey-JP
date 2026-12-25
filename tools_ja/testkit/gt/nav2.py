"""python3 nav.py in.ss out.ss goal  goal: 'N' 'S' 'E' 'W' (map edge) or 'x,y'"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct,collections
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
import os; g=GBA(os.environ.get('ROM',f'{JJP_SCR}/gacha.gba')); g.load_state(sys.argv[1])
POS=0x20032f4
def pos():
    d=g.read(0x2003200,0x24*20)
    for o in range(0x78,len(d)-0x24,0x24):
        if d[o]&1 and d[o+8]==0xff: return struct.unpack_from('<hh',d,o+0x10)
    return (0,0)
def layout():
    w,h,p=struct.unpack('<iiI',g.read(0x3003dd0,12))
    m=g.read(p,w*h*2); return w,h,[struct.unpack_from('<H',m,i*2)[0] for i in range(w*h)]
goal=sys.argv[3]
NOCLIP = len(sys.argv) > 4 and sys.argv[4] == 'noclip'
if NOCLIP:
    # テスト用：読みこんだマップの当たり判定（RAM の上）を消して、壁やしかけを通りぬける
    w_,h_,p_=struct.unpack('<iiI',g.read(0x3003dd0,12))
    blk=g.read(p_,w_*h_*2)
    for i in range(w_*h_):
        v=struct.unpack_from('<H',blk,2*i)[0]
        if v&0xC00:
            g.w8(p_+2*i+1,(v>>8)&~0x0C)
blocked=set(); fails={}; log=[]; steps=0; mapid0=None
D={(0,-1):'up',(0,1):'down',(-1,0):'left',(1,0):'right'}
def isgoal(x,y,w,h):
    if goal=='N': return y==7
    if goal=='S': return y==h-8
    if goal=='W': return x==7
    if goal=='E': return x==w-8
    gx,gy=map(int,goal.split(',')); return (x,y)==(gx,gy)
def flee():
    p=pos()
    for k in range(8):
        g.run(120)
        for _ in range(4): g.press('b',6,20); g.run(60)
        g.press('right',6,20); g.run(10); g.press('down',6,20); g.run(10); g.press('a',6,20); g.run(120)
        for _ in range(3): g.press('b',6,20); g.run(40)
        g.run(60)
        g.hold('up'); g.run(8); g.hold('none'); g.run(30)
        if pos()!=p: return
for it in range(400):
    w,h,M=layout(); x,y=pos()
    if isgoal(x,y,w,h):
        d=dict(N=(0,-1),S=(0,1),W=(-1,0),E=(1,0)).get(goal)
        if d: g.hold(D[d]); g.run(60); g.hold('none'); g.run(60)
        print('GOAL',x,y); break
    # BFS（人や木などのオブジェクトの所は通れない）
    od=g.read(0x2003278,0x24*16); objs=set()
    for o in range(0,len(od),0x24):
        if od[o]&1 and od[o+8] not in (0xff,0xfe): objs.add(struct.unpack_from('<hh',od,o+0x10))
    objs.discard((x,y))
    def bfs(objs):
        prev={(x,y):None}; q=collections.deque([(x,y)])
        while q:
            c=q.popleft()
            if isgoal(*c,w,h): return c,prev
            for dx,dy in D:
                n=(c[0]+dx,c[1]+dy)
                if not(0<=n[0]<w and 0<=n[1]<h) or n in prev or (c,n) in blocked: continue
                if M[n[1]*w+n[0]]&0x0C00 or (n in objs and not isgoal(*n,w,h)): continue
                prev[n]=c; q.append(n)
        return None,prev
    end,prev=bfs(objs)
    if not end: end,prev=bfs(set())   # 人が道をふさいでいるときは、動くのを待ちながら進む
    if not end: print('no path from',x,y); break
    path=[end]
    while prev[path[-1]]!=(x,y): path.append(prev[path[-1]])
    n=path[-1]; d=(n[0]-x,n[1]-y)
    g.hold(D[d]); g.run(16); g.hold('none'); g.run(4)
    for _ in range(30):
        if pos()!=(x,y): break
        g.run(4)
    p2=pos()
    if p2==(x,y):
        # battle or blocked?
        g.run(30); 
        if pos()==(x,y):
            g.shot(f'{JJP_SCR}/gt/nav_stuck%d.png'%(len(fails)%4)); fails[((x,y),n)]=fails.get(((x,y),n),0)+1
            if fails[((x,y),n)]>=4: blocked.add(((x,y),n))
            g.save_state(f'{JJP_SCR}/gt/battle.ss') if not fails.get('saved') else None; fails['saved']=1
            flee()
    steps+=1
g.shot(f'{JJP_SCR}/gt/nav_end.png'); g.save_state(sys.argv[2]); print('end',pos(),'steps',steps,'mapsec',hex(g.read(0x2000070,0x1c)[0x14]),'size',layout()[:2])
