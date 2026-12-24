import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for v,st in (('jp','team2'),('jp','gv50'),('e4','t104')):
    g=G(v,st); run_script(g,b'\x44'+struct.pack('<HH',56,3),3)
    g.st('tmp'); h=G(v,'tmp'); run_script(h,b'',5); print(v,st,hex(h.r32(0x3006a1c))); h.close(); g.close()
