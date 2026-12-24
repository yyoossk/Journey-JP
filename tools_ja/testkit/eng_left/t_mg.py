import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA('/tmp/eng.gba'); g.load_state('/tmp/fdx/ss/bag0_jp.ss'); g.run(10)
g.w32(0x3006a1c, int(sys.argv[1],16)); g.run(200); g.shot('/tmp/engl/mg_a.png')
g.press('a'); g.run(120); g.shot('/tmp/engl/mg_b.png'); g.close()
