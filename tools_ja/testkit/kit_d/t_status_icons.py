"""じょうたい いじょうの しるし（status_icon_fix.py）：たたかいの わくの BRN・SLP・FRZ・PAR・PSN・TOX を
  シングル（こちら・あいて）と ダブル（2 ひきずつ）で 写し、英語版と くらべる。
  python3 t_status_icons.py jp <ROM>   /   python3 t_status_icons.py e4
  → work/scratch/kd/shots/si_<t>.png（左上から BRN・SLP・FRZ・PAR・PSN・TOX、ダブル BRN・SLP・FRZ・PSN（2 ひきめは PAR））"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from PIL import Image
F = lib.F
t = sys.argv[1]
if len(sys.argv) > 2:
    F.V['jp'] = dict(F.V['jp'], rom=sys.argv[2])
ENEMY, PARTY = 0x02036388, 0x02036130
m = F.M('home', vers=(t,), tag='si_' + t)
g = m.G[t]
shots = []
for st, dbl in ((0x10, 0), (0x07, 0), (0x20, 0), (0x40, 0), (0x08, 0), (0x80, 0),
                (0x10, 1), (0x07, 1), (0x20, 1), (0x08, 1)):
    m.load('home'); m.run(400)
    m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 16 if dbl else 0, 7 if dbl else 0, 0), press=True)
    m.run(60); m.keys('B W30 B W30')
    g.w32(ENEMY + 0x50, st); g.w32(PARTY + 0x50, st)
    if dbl:
        g.w32(ENEMY + 100 + 0x50, st); g.w32(PARTY + 100 + 0x50, 0x40)
    m.script(b'\xb7', press=True)
    m.run(300); m.keys('B W400')
    shots += m.shot()
ims = [Image.open(x).convert('RGB').resize((480, 320), Image.NEAREST) for x in shots]
S = Image.new('RGB', (960, 320 * ((len(ims) + 1) // 2)))
for i, im in enumerate(ims):
    S.paste(im, ((i % 2) * 480, (i // 2) * 320))
S.save(f'{JJP_SCR}/kd/shots/si_%s.png' % t)
print(f'{JJP_SCR}/kd/shots/si_%s.png' % t)
