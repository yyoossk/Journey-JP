from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state('/tmp/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
step=20000; tot=0
while True:
    g.save_state('/tmp/sv5/_c.ss')
    g.bp(0x4,step,'/tmp/sv5/_b.txt'); tot+=step
    if open('/tmp/sv5/_b.txt').read(): break
print('chunk end',tot)
g.load_state('/tmp/sv5/_c.ss')
pcs=[]
for i in range(step):
    pcs.append(g.pc()); g.bp(0x4,1,'/tmp/sv5/_b.txt')
    if open('/tmp/sv5/_b.txt').read(): break
for p in pcs[-60:]: print(hex(p))
