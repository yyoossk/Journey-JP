import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp',sys.argv[1]); bad=None
for k in range(40):
    run_script(g,b'\x44'+struct.pack('<HH',1,3),3)
    if g.r32(0x3006a1c)!=0x81c8ddd: bad=k; break
print(bad)
