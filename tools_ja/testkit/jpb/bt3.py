import sys,os;sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
rom,t=sys.argv[1],sys.argv[2]
g=GBA(rom); g.load_state('/tmp/v104/v101_bt.ss'); g.run(30)
g.press('down'); g.run(10); g.press('right'); g.run(10); g.press('A')
for i in range(6): g.run(60); g.press('A')
g.run(200); g.shot('/tmp/jpb/r%s_0.png'%t)
g.save_state('/tmp/jpb/r%s_ow.ss'%t)
# walk in grass until battle (detect via screenshot change? just walk and check every step)
import hashlib
dirs=['up','down']*1
for n in range(120):
    k='left' if (n//4)%2==0 else 'right'
    g.hold(k); g.run(16); g.hold('none'); g.run(2)
    if n%10==9: g.shot('/tmp/jpb/r%s_w%d.png'%(t,n))
g.run(300); g.shot('/tmp/jpb/r%s_1.png'%t)
g.save_state('/tmp/jpb/r%s_after.ss'%t)
