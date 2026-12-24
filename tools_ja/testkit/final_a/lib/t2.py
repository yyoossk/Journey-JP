import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
a=G('e4','t104'); j=G('jp','intro3')
for base,n in ((0x2000000,0x40000),(0x3000000,0x8000)):
    A=a.rd(base,n); J=j.rd(base,n)
    for o in range(n):
        if A[o]==6 and J[o]==1: print(hex(base+o))
