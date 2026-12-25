import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/final_h')
import f
f.V['jp']['rom']=sys.argv[1]
from f import *
from PIL import Image
m=M('se0',('jp','e5'),'trw_se4'); reenter(m)
m.keys('S W60 D W30 A W90 A W60 D W30 D W30 D W30 D W30 A W90')
def scan(t,y0,y1):
    m.G[t].shot(f'{JJP_SCR}/trw/_s.png'); im=Image.open(f'{JJP_SCR}/trw/_s.png').convert('RGB')
    blue=[x for x in range(0,120) for y in range(y0,y1) if (lambda p:p[2]>150 and p[0]<120)(im.getpixel((x,y)))]
    red=[x for x in range(60,120) for y in range(y0,y1) if (lambda p:p[0]>200 and 60<p[1]<180 and p[2]<100)(im.getpixel((x,y)))]
    dark=sorted(set(x for x in range(0,120) for y in range(y0,y1) if sum(im.getpixel((x,y)))<300))
    return (min(blue),max(blue)) if blue else None, (min(red),max(red)) if red else None, dark
for row,(y0,y1) in (('abil',(124,134)),('nat',(140,150))):
    m.keys('D W40')
    res={}
    for t in m.G:
        bl=set(); rd=set(); dk=None
        for k in range(40):
            m.G[t].run(2); b,r,d=scan(t,y0,y1)
            if b: bl|=set(b)
            if r: rd|=set(r)
            dk=d
        res[t]=(min(bl),max(bl),min(rd) if rd else None,max(rd) if rd else None)
        # header end: last dark col < min arrow ; value start: first dark col > max arrow
        hdr=max([x for x in dk if x<min(bl)-0] or [0]); val=min([x for x in dk if x>max(bl)] or [0]); ve=max([x for x in dk if x<(min(rd) if rd else 120)] or [0])
        print(row,t,'arrowL',min(bl),max(bl),'arrowR',res[t][2:],'hdr_end',hdr,'val',val,ve)
