import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import struct,sys
d=open(f'{JJP_SCR}/colon/fix.gba','rb').read()
SJ=0x73123c; NJ=0x74963c
def tile(a,mode):
    rows=[]
    for y in range(8):
        lo,hi=d[a+2*y],d[a+2*y+1]
        bs=[hi,lo] if mode&1 else [lo,hi]
        r=[]
        for b in bs:
            px=[(b>>(6-2*k))&3 for k in range(4)] if mode&2 else [(b>>(2*k))&3 for k in range(4)]
            r+=px
        rows.append(r)
    return rows
for mode in range(4):
    print('mode',mode)
    i=0x9c
    a=0x200*(i>>4)+0x10*(i&15)
    for t in (tile(NJ+a,mode),tile(NJ+a+0x100,mode)):
        for r in t: print(''.join('.123'[p] for p in r))
