import sys; sys.path.insert(0,'/tmp/gt'); sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from one import *
from gacha_draw import setbet
import v105_gacha as G
m=int(sys.argv[1]); bet=[int(c) for c in sys.argv[2]]; out=sys.argv[3]
o=One('/tmp/gacha.gba','/tmp/gt/G%d.ss'%m,out)
o.press('a',30)
for k in range(6): o.g.run(30)
setbet(o,bet); o.snap('m%d_bet'%m)
c0=o.coins()
o.press('a',4)
sp=set()
for k in range(400):
    o.g.run(5)
    p=o.g.r32(0x200A44C)
    if p: 
        v=o.g.r16(p+0x1C)
        if v: sp.add(v)
    if k%40==0: o.snap('m%d_%03d'%(m,k))
pool=G.POOLS_V105[m-1]
print('machine',m,'coins',c0,'->',o.coins(),'species',sp,'in pool',[s in pool for s in sp])
o.g.save_state(out+'/m%d_end.ss'%m)
