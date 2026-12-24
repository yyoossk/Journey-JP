import sys,random; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
T=0x3006F78; FN=0x0816F2A5
g=GBA('/tmp/eng.gba'); g.load_state('/tmp/kitb/ss/sf3_kb.ss'); g.run(30)
g.save_state('/tmp/engl/fb/_s0.ss')
random.seed(3)
for k in range(40):
    g.load_state('/tmp/engl/fb/_s0.ss')
    for i in range(4): g.w32(0x3006EB8+4*i, random.getrandbits(32))
    g.call(0x0816F4B9, 2); g.run(5)
    ts=[i for i in range(16) if g.r8(T+40*i+4) and g.r32(T+40*i)==FN]
    if not ts: print('no task'); continue
    a=T+40*ts[0]; out=None
    for f in range(800):
        g.run(2)
        if g.r32(a)!=FN: break
        st=g.r16(a+8)
        if st in (0xB,0xC): out=1; break
        if st in (0xD,0xE,0xF,0x11,0x12): break
    if out:
        print('hooked',k,'tasks',ts); break
g.press('a',4,10); g.run(150)
print([(i,hex(g.r32(T+40*i))) for i in range(16) if g.r8(T+40*i+4)])
g.save_state('/tmp/engl/fb/_h1.ss'); g.shot('/tmp/engl/h1.png'); g.close()
