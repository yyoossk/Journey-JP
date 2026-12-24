import sys; sys.path.insert(0,'/tmp/play104_c/lib'); sys.path.insert(0,'/tmp/v104')
from d import *
import tele, collections
g=GBA(EN); g.load_state('/tmp/play104_c/ss/boot_t.en.ss')
for _ in range(6): g.press('b'); g.run(30)
sb=g.r32(SBP); print(hex(sb))
g.watch(sb, sb+0x4000)
tele.tele(g,47,0,4,5)
g.wlog('/tmp/play104_c/fw.log')
c=collections.Counter()
for l in open('/tmp/play104_c/fw.log'):
    p=l.split(); c[p[0]]+=1
print(c.most_common(30))
g.save_state('/tmp/play104_c/ss/ip_en.ss'); g.shot('/tmp/play104_c/shots/ip_en.png')
