"""#27：トレーナーの たたかい（シングル・ダブル）を スクリプトで はじめて わくを 写す。
  KD_ROM=… python3 t_trainer.py [jp|base] トレーナー番号 [double]"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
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
lib.sheet(shots, f'{JJP_SCR}/kd/shots/tr_%s_%d_sheet.png' % (t, tid), cols=5)
