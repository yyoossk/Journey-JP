import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
print(g.rd(0x3006A18,8).hex())
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
print(g.rd(0x3006A18,8).hex())
for k in range(20):
    g.bp(0,20000,'/dev/null'); x=g.rd(0x3006A18,8).hex()
    if x.startswith('0350'): print('corrupt after',k,hex(g.pc())); break
