import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv50')
for it in range(51,57):
    run_script(g,b'\x44'+struct.pack('<HH',it,3),3)
    g.st('tmp'); h=G('jp','tmp'); run_script(h,b'',5); print(it,hex(h.r32(0x3006a1c))); h.close()
