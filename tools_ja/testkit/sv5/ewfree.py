import sys; sys.path.insert(0,'/tmp/sv5')
from boot import *
import numpy as np
states=[('/home/claude/Journey-JP/work/journey_jp.gba',s) for s in ['/tmp/v104/bt.ss','/tmp/v104/bt_menu.ss','/tmp/v104/saf.ss','/tmp/v104/lor_talk.ss','/tmp/sv5/j1.ss','/tmp/sv5/bag_full.ss']]+[('/tmp/sv5/my.gba','/tmp/sv5/craft.ss'),('/tmp/sv5/my.gba','/tmp/sv5/tmbag.ss')]
acc=None
for rom,s in states:
    g=GBA(rom); g.load_state(s); g.run(2)
    m=np.frombuffer(g.read(0x2000000,0x40000,tmp='/tmp/sv5/_ew.bin'),dtype=np.uint8)
    z=(m==0)
    acc=z if acc is None else (acc&z)
    g.close()
# runs of zero
runs=[];i=0;n=len(acc)
while i<n:
    if acc[i]:
        j=i
        while j<n and acc[j]: j+=1
        if j-i>=1024: runs.append((hex(0x2000000+i),j-i))
        i=j
    else: i+=1
print(runs)
