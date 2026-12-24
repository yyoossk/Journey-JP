"""python3 setflag.py IN OUT flag[,flag..]"""
import sys
from duo import *
d=Duo(sys.argv[1])
for f in sys.argv[3].split(','):
    f=int(f,16)
    for i,g in enumerate(d.G):
        a=g.r32(SBP)+0x1270+f//8; g.w8(a, g.r8(a)|(1<<(f%8)))
d.save(sys.argv[2])
