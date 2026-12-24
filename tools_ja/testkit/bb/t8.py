import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/ng_camo_game.ss')
for i in range(4): g.press('down',6,14); g.run(6)
g.press('a',6,20); g.run(60)
for k in range(150):
    g.press('a',6,20); g.run(30)
sb1=g.r32(0x030054DC); j=g.r32(0x03000AD8)
print('flag byte',hex(g.r8(sb1+0x130D)),'jrn',hex(g.r32(j+4)) if j else 0,'stash',hex(g.r8(0x0203FFF2)))
g.shot('s/t8.png'); g.save_state('/tmp/bb/ng_camo_field.ss')
