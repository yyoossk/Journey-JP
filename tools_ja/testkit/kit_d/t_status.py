"""#27：あいてが じょうたい いじょう（やけど・どく・まひ・ねむり・こおり）の ときの わく（シングル・ダブル）を 写す。
  KD_ROM=… python3 t_status.py [jp|base]"""
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
ENEMY = 0x02036388
m = lib.M('home', vers=(t,), tag='st_' + t)
g = m.G[t]
shots = []
for st, dbl in ((0x10, 0), (0x08, 1), (0x40, 0), (0x03, 1), (0x20, 0)):
    m.load('home'); m.run(400)
    m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 16 if dbl else 0, 7 if dbl else 0, 0), press=True)
    m.run(60); m.keys('B W30 B W30')
    g.w32(ENEMY + 0x50, st)
    if dbl:
        g.w32(ENEMY + 100 + 0x50, 0x10)
    m.script(b'\xb7', press=True)
    m.run(300); m.keys('A W400 A W400')
    shots += m.shot()
lib.sheet(shots, '/tmp/kd/shots/st_%s_sheet.png' % t, cols=3)
