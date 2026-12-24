import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
v,st,n=sys.argv[1],sys.argv[2],int(sys.argv[3])
g=G(v,st)
for i in range(1,n):
    run_script(g,b'\x44'+struct.pack('<HH',i,3),3)
    if g.r32(0x3006a1c)!=0x81c8ddd: print(v,'cb2 change at',i,hex(g.r32(0x3006a1c))); break
g.st('g72'); g.pk('start',1,60); print(v,'after start',hex(g.r32(0x3006a1c)),i)
