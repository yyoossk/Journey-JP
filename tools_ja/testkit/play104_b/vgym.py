import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from duo import *
from PIL import Image, ImageChops
d=Duo('vm1'); d.tagp='vg'
print(enter(d,21,23), d.loc(0), d.loc(1), d.pos(0), d.pos(1))
CANS=[(x,y) for y in (10,12,14) for x in (1,3,5,7,9)]
REF={0:Image.open('shots/vm_43_6_s07_p00_en.png').convert('RGB').crop((8,118,232,156)),
     1:Image.open('shots/vm_43_6_s03_p00_jp.png').convert('RGB').crop((8,118,232,156))}
def diff(a,b):
    return sum(1 for p in ImageChops.difference(a,b).convert('L').getdata() if p>30)
def door(i):
    w,h,M=d.layout(i); return M[(7+7)*w+5+7]&0xC00
def check(i,c):
    g=d.G[i]
    x,y=c
    for tgt,f in (((x,y+1),'up'),((x-1,y),'right'),((x+1,y),'left'),((x,y-1),'down')):
        if d._follow(i,tgt): break
    g.hold(f); g.run(3); g.hold('none'); g.run(10)
    g.press('a',6,10); g.run(70)
    f=f'{JJP_SCR}/play104_b/shots/vg_%d_%d_%d.png'%(i,x,y); g.shot(f)
    hit=diff(Image.open(f).convert('RGB').crop((8,118,232,156)),REF[i])<40
    for _ in range(8):
        if d.ow(i): break
        g.press('b',6,10); g.run(40)
    return hit
for i in range(2):
    print('door',i,door(i))
    done=False
    for rnd in range(3):
        for c in CANS:
            if door(i)==0: done=True; break
            if check(i,c):
                print(i,'first at',c)
                for n in CANS:
                    if abs(n[0]-c[0])+abs(n[1]-c[1])==2 and (n[0]==c[0] or n[1]==c[1]):
                        check(i,n)
                        if door(i)==0: print(i,'second at',n); done=True; break
                break
        if done: break
    print('door',i,door(i))
d.save('vg0')
