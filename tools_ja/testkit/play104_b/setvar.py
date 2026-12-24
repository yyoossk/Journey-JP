"""python3 setvar.py IN OUT var=val[,..]（16進）"""
import sys
from duo import *
d=Duo(sys.argv[1])
for t in sys.argv[3].split(','):
    v,val=[int(x,16) for x in t.split('=')]
    for g in d.G: g.w16(g.r32(SBP)+0x139C+2*(v-0x4000), val)
d.save(sys.argv[2])
