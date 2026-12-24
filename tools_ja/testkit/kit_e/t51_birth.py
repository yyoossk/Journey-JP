# たんじょうのしま（36,56）に 三角の いし（lid 1）が 出ているか、話すと うごくか
from f import *
m = M('mewtwo', ('ke',), 'birth')
m.warp(36, 56, 15, 14)
m.keys('W60 .')
print([o for o in objs_live(m, 'ke')])
m.keys('U W30 U W30 A W200 .')
print([o for o in objs_live(m, 'ke')])
m.flush('t51_birth', 2); m.close()
