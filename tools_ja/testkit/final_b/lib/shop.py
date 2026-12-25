# python3 shop.py in.ss name g,n,x,y tx,ty [pre_a] [ndown]
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,hashlib; sys.path.insert(0,f'{JJP_TK}/final_b/lib'); from j import *
st,name,sp,tt=sys.argv[1:5]; pre=int(sys.argv[5]) if len(sys.argv)>5 else 1; nd=int(sys.argv[6]) if len(sys.argv)>6 else 45
j=J(st,out=f'{JJP_SCR}/final_b/ft'); j.setvar(0x4020,30000)
j.warp(*map(int,sp.split(',')),wait=250)
tx,ty=map(int,tt.split(','))
r=j.walkto((tx,ty),adj=True)
if r!='ok':
    for dx,dy in ((0,2),(0,-2),(2,0),(-2,0)):
        if j.walkto((tx+dx,ty+dy))=='ok': break
x,y=j.pos(); dx,dy=tx-x,ty-y
d=D2[(dx//max(1,abs(dx)) if dx else 0, dy//max(1,abs(dy)) if dy else 0)]
j.face(d); fs=[]; last=None; n=0
def sh(force=False):
    global last,n
    f=j.shot('%s_%02d'%(name,n)); n+=1
    h=hashlib.md5(Image.open(f).tobytes()).hexdigest()
    if h!=last or force: fs.append(f); last=h
for i in range(pre): j.press('a',50); sh()
DIR=sys.argv[7] if len(sys.argv)>7 else 'down'
for i in range(nd): j.press(DIR,25); sh()
for i in range(6): j.press('b',40); sh()
sheet(fs,f'{JJP_SCR}/final_b/ft/_%s.png'%name); print(name,r,j.pos(),len(fs))
