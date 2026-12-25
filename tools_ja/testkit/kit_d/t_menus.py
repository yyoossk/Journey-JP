"""#27：たたかいの とちゅうで バッグ・ポケモン（てもち）を 開いて もどったとき、あいての わくの 数字が のこるか（シングル・ダブル）。
  KD_ROM=… python3 t_menus.py [jp|base]（t_hp.py の ステート work/scratch/kd/ss/{single,double}_<t>.ss を 使う）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
shots = []
for st in ('single', 'double'):
    m = lib.M(f'{JJP_SCR}/kd/ss/%s_%s.ss' % (st, t), vers=(t,), tag='mn_%s_%s' % (t, st))
    if st == 'single':
        m.keys('B W40')            # ステートは わざの 一覧 なので もどる
    shots += m.shot()
    # バッグ（右）→ B
    m.keys('R W20 A W120'); shots += m.shot(); m.keys('B W160'); shots += m.shot()
    # ポケモン（下）→ B
    m.keys('L W20 D W20 A W120'); shots += m.shot(); m.keys('B W160'); shots += m.shot()
    m.close()
lib.sheet(shots, f'{JJP_SCR}/kd/shots/mn_%s_sheet.png' % t, cols=5)
