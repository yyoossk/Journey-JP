import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
v,st=sys.argv[1:3]; g=G(v,st)
for i in range(1,80):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
    c=g.r32(0x3006a1c)
    if c!=0x81c8ddd: print(v,'reset at',i,hex(c)); break
else: print(v,'ok')
