import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja')
from charmap import DEC
d=open(sys.argv[1],'rb').read()
u=lambda a: struct.unpack_from('<I',d,a)[0]
lit=lambda pc,off: u(((pc+4)&~3)+off)-0x8000000
NJ=lit(0x274d70,0x130); SJ=lit(0x274d9c,0x10c); SW=lit(0x274dcc,0xe0); SMJ=lit(0x274e08,0xa8)
def tile(a):
    rows=[]
    for y in range(8):
        lo,hi=d[a+2*y],d[a+2*y+1]; r=[]
        for b in (hi,lo): r+=[(b>>(6-2*k))&3 for k in range(4)]
        rows.append(r)
    return rows
def inkw(parts):
    mx=-1
    for t,ox in parts:
        for r in t:
            for x,p in enumerate(r):
                if p in (1,2): mx=max(mx,ox+x)
    return mx+1
JP=[b for b in range(0x01,0xF7) if not (0xA1<=b<=0xAA or 0xBA<=b<=0xEE or b==0xF0)]
LAT=[b for b in range(0x00,0xF7) if (0xA1<=b<=0xAA or 0xBA<=b<=0xEE or b==0xF0)]
bad=[]
for name,base in (('normalJP',NJ),('smallJP',SMJ)):
    for i in JP:
        o=0x200*(i>>4)+0x10*(i&15)
        w=inkw([(tile(base+o),0),(tile(base+o+0x100),0)])
        if w>8: bad.append((name,hex(i),DEC.get(i),w,8))
for i in JP:
    o=0x200*(i>>3)+0x20*(i&7)
    w=inkw([(tile(SJ+o),0),(tile(SJ+o+0x10),8),(tile(SJ+o+0x100),0),(tile(SJ+o+0x110),8)])
    if w>d[SW+i]: bad.append(('shortJP',hex(i),DEC.get(i),w,d[SW+i]))
# latin fonts: width tables used by width funcs
LT={0:0x78a43c,1:0x771e3c,2:0x77a03c,7:0x78223c,8:0x79263c,10:0x769c3c,11:0x761a3c,12:0x75983c,13:0x75163c}
for f,wt in LT.items():
    gb=wt+0x200
    for i in LAT:
        o=i<<6; adv=d[wt+i]
        w=inkw([(tile(gb+o),0),(tile(gb+o+0x20),0)] + ([(tile(gb+o+0x10),8),(tile(gb+o+0x30),8)] if adv>8 else []))
        if w>adv: bad.append(('latin%d'%f,hex(i),DEC.get(i),w,adv))
print(len(bad))
for b in bad: print(b)

for f in (8,11,0,1): print(f,[d[LT[f]+i] for i in range(0xA1,0xAB)], d[LT[f]+0xF0])
