# なみのりで 水の マスターに 話しかける（12ばんどうろ（20,17）の 117 シードラ）：りく（20,15）→ 下を 向いて A → なみのり → A
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
m = M('home', ('jp',), 'surftalk')
m.setflag(0x82C)
m.warp(37, 30, 20, 15, wait=250)
g = m.G['jp']
g.press('down', 2, 10); g.run(20)
m.keys('. A W60 . A W60 . A W60 . A W90 .')
print('いち', m.loc(), 'なみのり', bool(g.r8(0x02037590) & 8) if False else '', [(o['x'], o['y']) for o in F.objs_live(m, 'jp')])
m.keys('A W60 . A W60 . A W60 . A W60 .')
m.flush('surftalk', 4)
