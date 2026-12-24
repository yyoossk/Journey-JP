import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1])
for i,s in enumerate(sys.argv[2:]):
    g.load_state(s); g.run(30); g.shot('/tmp/colon/s/peek%d.png'%i)
    sb=struct.unpack('<I',g.read(0x3002780,4))[0]
    print(i,s,hex(sb), g.read(sb+4,2).hex() if 0x2000000<sb<0x2040000 else '-')
