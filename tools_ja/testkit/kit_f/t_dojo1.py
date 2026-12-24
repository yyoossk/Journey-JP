# Survival Dojo を ふつうに 動かして、たたかいの 前の 入れ物（0x0203C058）を 出す
from k import *
m = M('map_saf48_2', ('base',), 'dojo1')
ev = F.map_events(m, 'base')['objs'][0]; print(ev)
m.warp(48, 2, ev['x'], ev['y'] + 1, wait=150)
g = m.G['base']; g.press('up', 3, 10); g.run(20)
m.keys('A W60 A W60 A W60 . A W60 . A W60 .')   # 話す → Challenge
m.keys('A W80 . A W80 . A W80 .')
m.keys('A W80 . A W80 . A W80 . A W80 .')
open('/tmp/kitf/dojo_struct.bin', 'wb').write(m.rd('base', DOJO, 0x1AC))
m.flush('dojo1', 3)
