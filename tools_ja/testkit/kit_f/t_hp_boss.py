# あいての HP の 数字（kit_d #27）：伝説の ボス（オーラ）の たたかい。ハナダの どうくつ B1F の ミュウツー（work/scratch/play104_c/ss/mewtwo.jp.ss）
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
m = M('mewtwo', ('jp',), 'hpboss')
F.setteam(m)
m.warp(35, 74, 7, 13, wait=200)
m.keys('HU2 W20 A W200')
g = m.G['jp']
for k in range(36):
    g.press('a', 6, 20); g.run(40)
    if k >= 4 and k % 2 == 0: m.shot()
b1 = F.V['jp']['bmons'] + 0x8c
print('あいて', g.r16(b1), 'HP', g.r16(b1 + 0x2A), '/', g.r16(b1 + 0x2E), m.loc())
m.flush('hpboss', 4)
