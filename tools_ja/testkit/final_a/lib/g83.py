import sys; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *; from scr import *
g=G('jp','b11')
run_script(g,b'\x44'+struct.pack('<HH',12,3),0)
g.st('pre12')
k=0
while True:
    g.bp(0,500,'/dev/null'); k+=1
    if g.rd(0x3006A18,4).hex().startswith('0350'): break
print('chunk',k)
g.load_state(SS+'/pre12.jp.ss')
g.bp(0,500*(k-1),'/dev/null')
pcs=[]
for i in range(600):
    pcs.append((g.pc(),int(g.cmd('reg',14),16),int(g.cmd('reg',13),16)))
    if g.rd(0x3006A18,4).hex().startswith('0350'): break
    g.bp(0,1,'/dev/null')
for p in pcs[-60:]: print('%08X lr %08X sp %08X'%p)
