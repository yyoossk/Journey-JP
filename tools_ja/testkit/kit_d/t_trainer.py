"""#27：トレーナーの たたかい（シングル・ダブル）を スクリプトで はじめて わくを 写す。
  KD_ROM=… python3 t_trainer.py [jp|base] トレーナー番号 [double]"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1]; tid = int(sys.argv[2], 0); dbl = len(sys.argv) > 3
m = lib.M('home', vers=(t,), tag='tr_%s_%d' % (t, tid))
g = m.G[t]
m.run(400)
EMPTY = 0x0203FC80
g.w8(EMPTY, 0xFF)
flags = 0x80 | (1 if dbl else 0)
body = struct.pack('<BBBHIIIBHIIIIIB', 0x5C, flags, 0, tid, 0, EMPTY, 0, 0, 0, 0, 0, 0, 0, 0, 0)
m.script(body, press=True)
shots = []
for i in range(60):
    if i % 6 == 5: m.keys('A')
    else: m.run(25)
    if i % 3 == 0: shots += m.shot()
lib.sheet(shots, '/tmp/kd/shots/tr_%s_%d_sheet.png' % (t, tid), cols=5)
