from boot import *
import struct,sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja')
from charmap import enc
g=GBA('/home/claude/Journey-JP/work/journey_jp.gba'); g.load_state('/tmp/sv5/bag_full.ss'); g.run(2)
m=g.read(0x2000000,0x40000,tmp='/tmp/sv5/_ew.bin')
s=enc('スーパーボール')
i=m.find(s)
while i>=0:
    print('str',hex(0x2000000+i), m[i-8:i+20].hex())
    p=struct.pack('<I',0x2000000+i); j=m.find(p)
    while j>=0: print('  ptr at',hex(0x2000000+j), m[j-16:j+16].hex()); j=m.find(p,j+1)
    # also ptr to slightly before (prefix chars)
    for d in range(1,12):
        p=struct.pack('<I',0x2000000+i-d); j=m.find(p)
        if j>=0: print('  ptr-%d at'%d,hex(0x2000000+j), m[j-16:j+16].hex())
    i=m.find(s,i+1)
