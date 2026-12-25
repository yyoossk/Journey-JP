"""ハナダの じてんしゃや（41:6）の 店の人（9,3）と 話して、えらぶ窓（multichoice 0x73、x=0xB）を 写す。
トロフィーの窓が 右上に 重なるので、消えるまで 待ってからも 写す。sweep.py bike 41 6 -1 -1 の あとに 動かす
  JP_ROM=work/scratch/mcfix.gba FF_DIR=work/scratch/mcf python3 t_bike.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
m = M('map_bike', ('jp', 'e5'), 'bk')
m.warp(41, 6, 9, 4, wait=120)
for g in m.G.values(): g.press('up', 3, 10)
m.run(10)
m.keys('A W30 A W60 .')
for k in range(6):
    m.run(600); m.shot()
m.keys('D .')
m.flush('bk_sheet', cols=2)
