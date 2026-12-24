import sys
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/v104/lor_talk.ss')
for i in range(8): g.press('a',6,24); g.run(20)
g.run(300)
for i in range(3): g.press('a',6,24); g.run(20)
g.run(300)
open(sys.argv[2],'wb').write(g.read(0x2000000,0x40000))
g.shot(sys.argv[2]+'.png')
