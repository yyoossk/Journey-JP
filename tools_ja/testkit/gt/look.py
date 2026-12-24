import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state(sys.argv[2]); g.run(30)
sb=struct.unpack('<I',g.read(0x3002780,4))[0]
od=g.read(0x2003278,0x24)
print('pos',struct.unpack_from('<hh',od,0x10),'map',g.read(sb+4,2).hex())
g.shot(sys.argv[3])
