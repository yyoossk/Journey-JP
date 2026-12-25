# ステート（か 前の ステート）から キーを 押していき、1 こずつ 画面を とって 表に する（jp と base を ならべる）
#   python3 seq.py ステート 名前 'キー…' [保存する ステートの名前]
#   キーの書き方は f.py の M.keys（A B U D L R S=START E=SELECT Lb Rb W60=60 フレーム待つ . =画面）
#   SETUP=abra のように 用意（setup.py の 関数）を 先に する
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
import setup
st, name, ks = sys.argv[1:4]
vers = tuple(os.environ.get('VERS', 'jp,base').split(','))
m = F.M(st, vers, name)
m.run(20)
for s in os.environ.get('SETUP', '').split(','):
    if s: getattr(setup, s)(m)
rows = []
for part in ks.split('|'):
    rows += m.keys(part + ' .')
pairs(rows, f'{JJP_SCR}/kita/%s.png' % name) if len(vers) > 1 else sheet([r[0] for r in rows], f'{JJP_SCR}/kita/%s.png' % name, 4)
if len(sys.argv) > 4:
    m.save(sys.argv[4])
m.close()
