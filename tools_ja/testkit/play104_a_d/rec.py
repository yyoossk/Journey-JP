"""歩いて途中の会話・戦闘を記録: python3 rec.py IN OUT name goal..."""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os; sys.path.insert(0,f'{JJP_SCR}/play104_a')
import nv; nv.ROMS['jp']=f'{JJP_SCR}/jp104_b.gba'
from PIL import Image
_lo=nv.live_objs
nv.live_objs=lambda g: [o for o in _lo(g) if o[0]<250]
inp,out,name=sys.argv[1:4]; goals=sys.argv[4:]
S=f'{JJP_SCR}/play104_a/d/sh/'
res={}
for v in ('en','jp'):
    g=nv.open_g(v,inp); fs=[]
    orig=g.press
    def pr(k,on=4,off=12,g=g,fs=fs,orig=orig,v=v):
        if k=='a' and g.r32(0x3006A1C)!=0x81c8ddd:
            b2=0x2002d4c
            if g.r16(b2) and g.r16(b2+0x2E):
                mh=g.r16(b2+0x2E)
                if g.r16(b2+0x2A)<mh: g.w16(b2+0x2A,mh)
                for q in range(4):
                    if g.r8(b2+0x24+q)<5: g.w8(b2+0x24+q,16)
        r=orig(k,on,off)
        if k=='a':
            g.run(30); f=S+'_%s_%03d_%s.png'%(name,len(fs),v); g.shot(f); fs.append(f)
        return r
    g.press=pr
    for gl in goals:
        if ',' in gl: gl=tuple(map(int,gl.split(',')))
        ok=nv.goto(g,gl,maxit=600)
        print(v,gl,ok,nv.pos(g),hex(nv.mapid(g)[0]))
    nv.save(g,out); res[v]=fs; g.close()
n=max(len(res['en']),len(res['jp']))
print('frames',len(res['en']),len(res['jp']))
per=40
for p in range(0,n,per):
    rows=min(per,n-p)
    im=Image.new('RGB',(484,162*rows),(60,60,60))
    for i in range(rows):
        for j,v in enumerate(('en','jp')):
            if p+i<len(res[v]): im.paste(Image.open(res[v][p+i]),(244*j,162*i))
    # 2列に並べる
    half=(rows+1)//2
    im2=Image.new('RGB',(976,162*half),(60,60,60))
    im2.paste(im.crop((0,0,484,162*half)),(0,0)); im2.paste(im.crop((0,162*half,484,162*rows)),(492,0))
    im2.save(S+'%s_%d.png'%(name,p//per))
