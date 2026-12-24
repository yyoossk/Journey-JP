"""#27：あいての とくせいの 帯（いかく）が 出るときに わくと かさならないか（シングル・ダブル）。
  KD_ROM=… python3 t_popup.py [jp|base]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
shots = []
for args in ((130, 30), (130, 30, 130, 30)):
    m = lib.M('home', vers=(t,), tag='pp_%s_%d' % (t, len(args)))
    m.run(400); m.wild(*args); m.run(200)
    for i in range(40):
        m.keys('A') if i % 8 == 7 else m.run(20)
        if i % 2 == 0: shots += m.shot()
    m.close()
lib.sheet(shots, '/tmp/kd/shots/pp_%s_sheet.png' % t, cols=8)
