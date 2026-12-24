"""#27：たたかいの とちゅうで あいてが まひ（でんじは）・やけど（おにび）に なったとき、わくの 帯・数字・アイコンが こわれないか。
  KD_ROM=… python3 t_status2.py [jp|base]"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
F = lib.F
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
shots = []
for mv in (86, 261):
    m = lib.M('home', vers=(t,), tag='s2_%s_%d' % (t, mv))
    g = m.G[t]
    m.run(400)
    F.setteam(m, [(150, [mv, 105, 540, 396], 0)] + F.TEAM[1:])
    m.wild(19, 5); m.run(300); m.keys('A W400 A W400')
    shots += m.shot()
    m.keys('A W60 A W60')
    for i in range(30):
        m.run(20)
        if i % 3 == 0: shots += m.shot()
    m.close()
lib.sheet(shots, '/tmp/kd/shots/s2_%s_sheet.png' % t, cols=6)
