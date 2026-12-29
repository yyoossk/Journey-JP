"""たたかいの あとで BOX18（ボックス19 の 詰めた データ）が かわっていないか：python3 t_box18.py [jp|old]"""
from common import *
seed_states()
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
M = f.M('map_d81', (t,), tag='b18' + t); g = M.G[t]
before = g.read(BOX18, 0x780)
M.warp(35, 81, 20, 18); g.hold('up'); g.run(3); g.hold('none'); g.run(30)
for i in range(30):
    g.press('a', 6, 20); g.run(40)
g.run(300)
for i in range(6):
    g.press('a', 6, 20); g.run(60)
after = g.read(BOX18, 0x780)
diff = [i for i in range(0x780) if before[i] != after[i]]
print(t, 'BOX18 の かわった バイト', len(diff), ('%X〜%X（%d〜%d ばんめ）' % (BOX18 + diff[0], BOX18 + diff[-1], diff[0] // 64 + 1,
      diff[-1] // 64 + 1)) if diff else '', 'NG' if diff else 'OK')
