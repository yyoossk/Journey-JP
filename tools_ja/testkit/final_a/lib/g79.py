import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
a=g.rd(0x3000000,0x8000)
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
g.run(1)
b=g.rd(0x3000000,0x8000)
diff=[i for i in range(0x8000) if a[i]!=b[i]]
# group
runs=[];s=None;p=None
for i in diff:
    if s is None or i>p+16: 
        if s is not None: runs.append((s,p))
        s=i
    p=i
runs.append((s,p))
for s,e in runs: print(hex(0x3000000+s),hex(0x3000000+e))
print(a[0x6A18:0x6A30].hex()); print(b[0x6A18:0x6A30].hex())
