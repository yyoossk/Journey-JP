import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
v,st=sys.argv[1:3]; g=G(v,st)
for i in (56,57,58):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),10)
    print(v,i,hex(g.r32(0x3006a1c)))
