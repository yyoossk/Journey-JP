from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state('/tmp/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
for i in range(30):
    n=g.bp(0x80000C0, 300000, '/tmp/sv5/bpr.txt')
    if n: print('hit at chunk',i, open('/tmp/sv5/bpr.txt').read()); break
    print(hex(g.pc()), end=' ')
g.save_state('/tmp/sv5/pre.ss')
