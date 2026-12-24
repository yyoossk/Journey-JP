from boot import *
import sys
g=GBA('/tmp/sv5/full.gba',sav='/tmp/sv5/tb.sav'); g.load_state('/tmp/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
for a in (0x8000344,0x8288fb8,0x82adc6a,0x82add80,0x82b1dba,0x82b81ae,0x82bc332,0x82bd132,0x82c6090,0x82c62e4,0x82c793c,0x8000300,0x8000342,0x815ee90):
    pass
tgt=int(sys.argv[1],16)
n=g.bp(tgt, 6000000, '/tmp/sv5/bpr.txt'); print(hex(tgt),n, open('/tmp/sv5/bpr.txt').read()[:300])
