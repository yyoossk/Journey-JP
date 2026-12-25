import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys,struct
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
g=GBA(f'{JJP_ROOT}/work/journey_jp.gba')
def pos():
    d=g.read(0x2003200,0x24*20)
    for o in range(0x78,len(d)-0x24,0x24):
        if d[o]&1 and d[o+8]==0xff: return struct.unpack_from('<hh',d,o+0x10)
def lay(): return struct.unpack('<iiI',g.read(0x3003dd0,12))
g.load_state(sys.argv[1]); w,h,p=lay()
m=g.read(p,w*h*2); M=[struct.unpack_from('<H',m,i*2)[0] for i in range(w*h)]
ok=lambda x,y: 7<=x<w-7 and 7<=y<h-7 and not M[y*w+x]&0xC00
rows=[y for y in range(h) if any(ok(x,y) for x in range(w))]; yb=max(rows)
for xt in [x for x in range(w) if ok(x,yb)]:
    g.load_state(sys.argv[1])
    # walk: first horizontally on row yb
    for _ in range(40):
        x,y=pos()
        if (x,y)==(xt,yb): break
        if y<yb and ok(x,y+1): k='down'
        elif x<xt: k='right'
        elif x>xt: k='left'
        else: k='down'
        g.hold(k); g.run(16); g.hold('none'); g.run(4)
    g.hold('down'); g.run(40); g.hold('none'); g.run(120)
    if lay()!=(w,h,p): g.save_state(sys.argv[2]); print('exit at',xt,yb,pos()); break
else: print('no exit')
