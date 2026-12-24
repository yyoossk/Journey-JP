import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','gv50')
for i in range(51,101):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
    c=g.r32(0x3006a1c)
    if c!=0x81c8ddd:
        print('changed at',i,hex(c)); g.sh('gvx'); g.run(120); g.sh('gvy'); break
