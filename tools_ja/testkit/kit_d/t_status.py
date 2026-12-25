"""#27：あいてが じょうたい いじょう（やけど・どく・まひ・ねむり・こおり）の ときの わく（シングル・ダブル）を 写す。
  KD_ROM=… python3 t_status.py [jp|base]"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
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
lib.sheet(shots, f'{JJP_SCR}/kd/shots/st_%s_sheet.png' % t, cols=3)
