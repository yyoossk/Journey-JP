"""むげんスプレー（kit_c #20）：くさむらで 見える 野生が 出るか。python3 t_repel_walk.py ROM名 ステート on|off|spray [frames]
   JRN+0x63A の bit6 を じかに 入れて、左右に 歩きながら 見える 野生（gObjectEvents の うち 主人公・つれあるき 以外で
   うごく もの）の 数を 数える。てもちの 先頭は Lv100（ステートの まま）、野生の レベルは それより 低い"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
ver, st, mode = sys.argv[1:4]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 1800
m = M(st, (ver,), 'rw_%s_%s' % (ver, mode))
g = m.G[ver]
m.run(30)
j = g.r32(0x03000AD8)
b = g.r8(j + 0x63A)
g.w8(j + 0x63A, (b | 0x40) if mode == 'on' else (b & ~0x40))
if mode == 'spray':                       # ふつうの むしよけ（VAR_REPEL_STEP_COUNT 0x4021）を 250 ほ
    g.call(0x8139029, 0x4021, 250)
print('VAR_REPEL_STEP_COUNT', g.call(0x8138F95, 0x4021))
OBJ = 0x200495c
def objs():
    out = []
    for i in range(16):
        o = OBJ + 0x24 * i
        if g.r8(o) & 1:
            out.append((i, g.r16(o + 4), g.r8(o + 8)))
    return out
def wild(): return [x for x in objs() if x[1] > 1000 and x[2] not in (254, 255)]
base = set()
print('はじめの 物', objs())
mx = 0; seen = set(); fs = []; battles = 0
for k in range(N // 60):
    g.hold('left' if (k // 2) % 2 == 0 else 'right')
    m.run(60)
    g.hold('none')
    if not m.in_ow(ver):
        battles += 1
        m.keys('B W60 B W60')
    cur = wild()
    mx = max(mx, len(cur))
    for x in cur: seen.add(x[1])
    if k % 6 == 0: fs += m.keys('.')
print(ver, st, mode, '見える 野生の 数の いちばん多い', mx, 'みかけた 絵の 番号', sorted(seen)[:20], 'たたかい', battles)
sheet([x[0] for x in fs[:8]], f'{JJP_SCR}/kc/rw_%s_%s.png' % (ver, mode), 4)
