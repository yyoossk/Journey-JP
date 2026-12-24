import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
import numpy as np
states=[('/home/claude/Journey-JP/work/journey_jp.gba',s) for s in ['/tmp/v104/bt.ss','/tmp/v104/saf.ss','/tmp/sv5/j1.ss']]+[('/tmp/sv5/my.gba','/tmp/sv5/craft.ss'),('/tmp/sv5/my.gba','/tmp/sv5/tmbag.ss')]
acc=None
for rom,s in states:
    g=GBA(rom); g.load_state(s); g.run(2)
    m=np.frombuffer(g.read(0x203CD00,0x3300,tmp='/tmp/sv5/_ew.bin'),dtype=np.uint8)
    nz=m!=0
    acc=nz if acc is None else (acc|nz)
    g.close()
idx=np.nonzero(acc)[0]
# ranges
r=[];s=idx[0];p=s
for i in idx[1:]:
    if i>p+16: r.append((hex(0x203CD00+s),hex(0x203CD00+p+1))); s=i
    p=i
r.append((hex(0x203CD00+s),hex(0x203CD00+p+1)))
print(r)
