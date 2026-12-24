# ステート（か 前の ステート）から キーを 押していき、1 こずつ 画面を とって 表に する（jp と base を ならべる）
#   python3 seq.py ステート 名前 'キー…' [保存する ステートの名前]
#   キーの書き方は f.py の M.keys（A B U D L R S=START E=SELECT Lb Rb W60=60 フレーム待つ . =画面）
#   SETUP=abra のように 用意（setup.py の 関数）を 先に する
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
pairs(rows, '/tmp/kita/%s.png' % name) if len(vers) > 1 else sheet([r[0] for r in rows], '/tmp/kita/%s.png' % name, 4)
if len(sys.argv) > 4:
    m.save(sys.argv[4])
m.close()
