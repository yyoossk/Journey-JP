from boot import *
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/ngx.sav'); g.load_state('/tmp/sv5/pre_ff.ss')
g.hold('START')
print(g.bp(0x0, 400000, '/tmp/sv5/bp0.txt'))
print(open('/tmp/sv5/bp0.txt').read()[:300])
