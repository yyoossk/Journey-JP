import sys,os; sys.path.insert(0,'/tmp/colon/lib'); from j import *
j=J('/tmp/final_a/ss/team.jp.ss'); j.run(5)
h=j.rd(MAPH,0x1c)
d=ROMD
for gi in range(-40,42):
    gp=u32(0x133ca1c+4*gi)-0x8000000
    if not 0<=gp<len(d): continue
    for n in range(100):
        v=u32(gp+4*n)-0x8000000
        if 0<=v<len(d)-0x1c and d[v:v+0x1c]==h: print('found idx',gi,n)
