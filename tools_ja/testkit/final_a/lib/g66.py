import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
for it in (58,60,100,200,57):
    g=G('jp','gv56'); run_script(g,b'\x44'+struct.pack('<HH',it,3),5)
    print(it,hex(g.r32(0x3006a1c))); g.close()
