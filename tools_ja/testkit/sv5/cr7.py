from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pcw.ss')
for f in range(300):
    g.save_state('/tmp/sv5/pcw_pre.ss')
    g.run(1)
    pc=g.pc()
    if not (0x8000000<=pc<0xA000000 or pc<0x4000 or 0x3000000<=pc<0x3008000):
        print('frame',f,hex(pc)); break
