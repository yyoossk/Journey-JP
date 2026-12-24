import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for v,st in (('jp','team2'),('jp','gv50'),('e4','t104')):
    g=G(v,st); sb=g.r32(0x30054dc)
    print(v,st,g.rd(sb+0x1A90,8).hex(), g.rd(sb+0x36A0,8).hex()); g.close()
