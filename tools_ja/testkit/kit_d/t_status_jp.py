"""じょうたい いじょうの しるし（status_icon_fix.py、日本語の どく・まひ・ねむり・こおり・やけど・しもやけ）：
  シングル・ダブルで 7 つ（もうどく 0x80・しもやけ 0x1000 も）と、ねむり 1 ターンから さめた あと（しるしが のこらないか）。
  python3 t_status_jp.py <jp|e4> <ROM> <名前>  → work/scratch/kd/shots/sj_<名前>.png（CURE_ONLY=1 で さめる 所だけ）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
F = lib.F
t, rom, tag = sys.argv[1], sys.argv[2], sys.argv[3]
if t != 'e4':
    F.V[t] = dict(F.V['jp'], rom=rom)
ENEMY, PARTY = 0x02036388, 0x02036130
m = lib.M('home', vers=(t,), tag=tag)
g = m.G[t]
shots = []
ST = (0x08, 0x40, 0x07, 0x20, 0x10, 0x1000, 0x80)
cases = [] if os.environ.get('CURE_ONLY') else [(s, 0) for s in ST] + [(s, 1) for s in ST]
for st, dbl in cases:
    m.load('home'); m.run(400)
    m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 16 if dbl else 0, 7 if dbl else 0, 0), press=True)
    m.run(60); m.keys('B W30 B W30')
    g.w32(ENEMY + 0x50, st); g.w32(PARTY + 0x50, st)
    if dbl:
        g.w32(ENEMY + 100 + 0x50, st); g.w32(PARTY + 100 + 0x50, st)
    m.script(b'\xb7', press=True)
    m.run(300); m.keys('B W400')
    shots += m.shot()
# ねむり 1 ターン → さめる（こちら・あいて）。こちらは わざ 1 つめ
for dbl in (0, 1):
    m.load('home'); m.run(400)
    F.setteam(m, [(150, [150, 150, 150, 150], 0), (384, [150, 150, 150, 150], 0)] + F.TEAM[2:])
    m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 16 if dbl else 0, 7 if dbl else 0, 0), press=True)
    m.run(60); m.keys('B W30 B W30')
    g.w32(ENEMY + 0x50, 1); g.w32(PARTY + 0x50, 1)
    if dbl:
        g.w32(ENEMY + 100 + 0x50, 0x10); g.w32(PARTY + 100 + 0x50, 0x1000)
    m.script(b'\xb7', press=True)
    m.run(300); m.keys('B W400')
    shots += m.shot()
    keys = 'A W40 A W60' if not dbl else 'A W40 A W60 A W60 A W40 A W60 A W60'
    m.keys(keys)
    for i in range(16):
        m.run(60); m.keys('B W5')
    shots += m.shot()
out = f'{JJP_SCR}/kd/shots/sj_%s.png' % tag
lib.sheet(shots, out, cols=4)
print(out, len(shots))
open(f'{JJP_SCR}/kd/shots/sj_%s.list' % tag, 'w').write('\n'.join(shots))
