from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/trs21.ss')
for t in range(22,36):
    k='START' if t%7==6 else 'A'
    g.save_state('/tmp/sv5/pre_t.ss')
    g.press(k)
    cb=g.r32(0x3006A18+4)
    if cb==0x81c9049: print('during press t',t); break
    for f in range(26):
        g.save_state('/tmp/sv5/pre_f.ss')
        g.run(1)
        cb=g.r32(0x3006A18+4)
        if cb==0x81c9049: print('t',t,'f',f); raise SystemExit
    print(t,hex(cb))
