import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from duo import *
d=Duo('vm1'); g=d.G[1]
def dump():
    return g.read(0x2000000,0x40000,tmp=f'{JJP_SCR}/play104_b/_e.bin')+g.read(0x3000000,0x8000,tmp=f'{JJP_SCR}/play104_b/_i.bin')
A1=dump()
for k in range(12): g.press('b',6,10); g.run(50)
g.shot(f'{JJP_SCR}/play104_b/fc1.png')
F1=dump()
# talk to sailor again? walk up a few steps: free state
g.hold('up'); g.run(20); g.hold('none'); g.run(30)
F2=dump()
d.load('r6b'); F3=dump()
d.load('sf1'); F4=dump()
# dialog state 2: from Saffron sweep? use talk on sign: approach
d.load('r5'); approach(d,32,35,'up'); g.press('a',6,10); g.run(60); A2=dump()
g.press('b',6,10); g.run(60); A3=dump()
def addr(o): return 0x2000000+o if o<0x40000 else 0x3000000+o-0x40000
for o in range(len(A1)):
    if A1[o]==A2[o]==A3[o] and F1[o]==F2[o]==F3[o]==F4[o] and A1[o]!=F1[o]:
        print(hex(addr(o)),A1[o],F1[o])
