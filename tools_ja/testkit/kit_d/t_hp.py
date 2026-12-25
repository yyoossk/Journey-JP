"""#27 あいての HP の 数字の 確かめ：KD_ROM=… python3 t_hp.py [jp|base]
  シングル（コラッタ）・ダブル（コラッタ・ポッポ）を はじめ、わざを 当てて HP が へる とちゅうを 4 フレームごとに 写す。
  ステートは work/scratch/kd/ss/{single,double}_<t>.ss に のこす"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
m = lib.M('home', vers=(t,), tag='hp_' + t)
g = m.G[t]
shots = []
for name, args in (('single', (19, 5)), ('double', (19, 5, 16, 7))):
    m.load('home'); m.run(400); m.wild(*args); m.run(300); m.keys('A W400 A W400')
    g.save_state(f'{JJP_SCR}/kd/ss/%s_%s.ss' % (name, t))
    shots += m.shot()
    # たたかう → 1 つめの わざ（ダブルは あいての 1 ぴきめ）
    if name == 'single':
        # あいての HP を 900/999 に（すこしずつ へるのを 見る）
        g.w16(0x2002D4C + 0x8C + 0x2A, 900); g.w16(0x2002D4C + 0x8C + 0x2E, 999); m.run(2); shots += m.shot()
    if name == 'single':
        m.keys('A W60 A W60')
    else:
        m.keys('A W60 A W60 A W60 A W60 A W60 A W60')   # ミュウツー：たたかう・わざ・あいて、レックウザ：たたかう・わざ・あいて
    for i in range(90 if name == 'double' else 70):
        m.run(4)
        if i % 5 == 0:
            shots += m.shot()
    m.run(300); shots += m.shot()
lib.sheet(shots, f'{JJP_SCR}/kd/shots/hp_%s_sheet.png' % t, cols=6)
print(len(shots))
