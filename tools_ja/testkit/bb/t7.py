import sys; sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
g=GBA(sys.argv[1]); g.load_state('/tmp/bb/ng_camo.ss')
J=0x03000AD8
for i in range(400):
    g.press('a',6,20); g.run(20)
    j=g.r32(J)
    if j and g.r32(j+4)==0x314E524A:
        sb1=g.r32(0x030054DC); print('JRN ok at',i,'flag byte',hex(g.r8(sb1+0x130D)),'stash',hex(g.r8(0x0203FFF2))); break
for k in range(100): g.press('a',6,20); g.run(20)
sb1=g.r32(0x030054DC); print('later flag byte',hex(g.r8(sb1+0x130D)))
g.shot('s/t7.png'); g.save_state('/tmp/bb/ng_camo_game.ss')
