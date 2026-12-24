"""#27：たたかいの とちゅうで バッグ・ポケモン（てもち）を 開いて もどったとき、あいての わくの 数字が のこるか（シングル・ダブル）。
  KD_ROM=… python3 t_menus.py [jp|base]（t_hp.py の ステート /tmp/kd/ss/{single,double}_<t>.ss を 使う）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
shots = []
for st in ('single', 'double'):
    m = lib.M('/tmp/kd/ss/%s_%s.ss' % (st, t), vers=(t,), tag='mn_%s_%s' % (t, st))
    if st == 'single':
        m.keys('B W40')            # ステートは わざの 一覧 なので もどる
    shots += m.shot()
    # バッグ（右）→ B
    m.keys('R W20 A W120'); shots += m.shot(); m.keys('B W160'); shots += m.shot()
    # ポケモン（下）→ B
    m.keys('L W20 D W20 A W120'); shots += m.shot(); m.keys('B W160'); shots += m.shot()
    m.close()
lib.sheet(shots, '/tmp/kd/shots/mn_%s_sheet.png' % t, cols=5)
