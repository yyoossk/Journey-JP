import sys,struct
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/fx2.gba')
g.load_state('/tmp/fxscan/menu.ss')
m=g.read(0x02000000,0x40000)
for tag in (b'ITEX',b'TMEX'):
    i=m.find(tag); print(tag,hex(0x02000000+i) if i>=0 else None)
g.close()
