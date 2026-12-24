from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pre_ff.ss')
g.hold('START')
g.watch(0x3006A18,0x3006A20)
g.run(1)
g.wlog('/tmp/sv5/wc.txt')
print(open('/tmp/sv5/wc.txt').read()[:800])
