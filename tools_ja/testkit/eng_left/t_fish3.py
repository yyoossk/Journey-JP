import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0,f'{JJP_ROOT}/tools_ja/testkit/kit_b')
from f import *
import random
t='kb'; rod=2
m = M('sf3', (t,), 'fish')
m.run(30)
m.setvar(0x40FC, (m.getvar(t, 0x40FC) & ~3))
g = m.G[t]; st=f'{JJP_SCR}/engl/fb/_f.ss'; g.save_state(st)
TASKS, FN = 0x3006F78, 0x0816F2A5
STUB = 0x0203FF00
random.seed(5)
for k in range(30):
    g.load_state(st)
    for i in range(4): g.w32(0x3006EB8 + 4 * i, random.getrandbits(32))
    stub = struct.pack('<HHHHI', 0x2000 | rod, 0x4B01, 0x4718, 0x46C0, 0x0816F4B9)
    for i, b in enumerate(stub): g.w8(STUB + i, b)
    m.script(b'\x23' + struct.pack('<I', STUB | 1), press=False)
    g.press('a', 6, 20); g.run(20)
    ti = [i for i in range(16) if g.r32(TASKS + 40 * i) == FN and g.r8(TASKS + 40 * i + 4)]
    if not ti: continue
    a = TASKS + 40 * ti[0]; out=None
    for f_ in range(800):
        g.run(2)
        if g.r32(a) != FN or not g.r8(a + 4): break
        step = g.r16(a + 8)
        if step in (0xB, 0xC): out='hook'; break
        if step in (0xD, 0xE, 0xF, 0x11, 0x12): break
    if out:
        print('hooked at try',k)
        g.press('a',4,10); g.run(300); m.shot('fish')
        g.save_state(f'{JJP_SCR}/engl/fb/_h.ss')
        g.run(60); g.press('b',4,10); g.run(30); m.shot('fish'); g.run(30); m.shot('fish')
        g.press('a',4,10); g.run(30); m.shot('fish')
        g.load_state(f'{JJP_SCR}/engl/fb/_h.ss') if False else None
        break
m.flush('fish',5)

# 2: A を おしつづけて つりあげる
g.load_state(f'{JJP_SCR}/engl/fb/_h.ss'); g.hold('a')
for n in range(12):
    g.run(60); m.shot('fish2')
g.hold('none')
for n in range(4):
    g.run(40); m.shot('fish2')
m.flush('fish2',4)
