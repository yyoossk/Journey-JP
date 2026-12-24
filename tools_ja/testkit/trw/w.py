import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja'); sys.path.insert(1,'/tmp/fixw')
from charmap import enc
from emu import E
e=E('/tmp/jpfinal3.gba'); LB=0x0203F800
for s in sys.argv[1:]:
    for l in s.split('\\n'):
        e.wbytes(LB, enc(l)+b'\xff'); print(e.call(0x08275225,0,LB,0), l)
    print()
