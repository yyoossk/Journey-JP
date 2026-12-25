"""タマムシデパートの エレベーター（44:6）：えらぶ窓（multichoice 0x83）と 右上の「いまは ○かい」の窓。
トロフィーの窓が 消えるまで 待ってから 写す。5かい・1かい を えらんで のりなおす。sweep.py dept 44 6 -1 -1 の あとに 動かす
  JP_ROM=work/scratch/mcfix.gba FF_DIR=work/scratch/mcf python3 t_elev.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
m = M('map_dept', ('jp', 'e5'), 'el')
L = layout(m, 'jp')
occ = {(o['x'], o['y']) for o in objs_live(m, 'jp')}
for dx, dy, face in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down')):
    if passable(L, dx, 2 + dy) and (dx, 2 + dy) not in occ:
        break
print('spot', dx, 2 + dy, face)
m.warp(44, 6, dx, 2 + dy, wait=120)
for g in m.G.values(): g.press(face, 3, 10)
m.run(1500); m.keys('. A W30 . A W30 .')
m.keys('A W30 A W60 .')         # 「なんがいに いきますか？」と えらぶ窓・いまは の窓
m.keys('A W400 .')              # 5かい
for g in m.G.values(): g.press(face, 3, 10)
m.keys('A W30 A W60 .')         # いまは 5かい
m.keys('D*4 . A W400 .')        # 1かい
m.keys('A W30 A W60 . B W60 .')
m.flush('el_sheet', cols=2)
