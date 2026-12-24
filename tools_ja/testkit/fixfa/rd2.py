import sys,struct; sys.path.insert(0,'/tmp/fixfa'); from fa import *
for st in ('menu0','shop'):
    g=G('jp',st); g.run(5)
    p=g.r32(0x3000AD8); print(st,'ptr',hex(p))
    if p: print(g.rd(p,16).hex())
    g.close()
