"""#10 L・R の 確かめ：python3 t_lr.py ROM [ステート]
  L だけ → てもち、R だけ → バッグ、B で とじると フィールド（STARTメニューは 出ない）、
  L＋SELECT → チートの 入れ物、L を 押したまま A → 開かない、ボタンの せってい L＝A → 開かない"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
ROM = sys.argv[1]
SS = sys.argv[2] if len(sys.argv) > 2 else f'{JJP_SCR}/final_d/ss/home_jp.ss'
OUT = f'{JJP_SCR}/kd/shots'
OW = 0x81C8DDD
def cb2(g): return g.r32(0x3006A1C)
def new():
    g = GBA(ROM, sav=f'{JJP_SCR}/kd/lr.sav'); g.load_state(SS); g.run(30); return g
res = []
def case(name, fn):
    g = new(); r = fn(g); g.shot('%s/lr_%s.png' % (OUT, name)); res.append((name, r)); g.close()

def lonly(g):
    g.press('l', 6, 6); g.run(90); a = cb2(g)
    g.shot(OUT + '/lr_l_menu.png')
    g.press('b', 6, 6); g.run(150); b = cb2(g)
    g.run(60)
    g.press('down', 6, 6); g.run(30)
    return 'menu=%X back=%X %s' % (a, b, 'OK' if a != OW and b == OW else 'NG')
def ronly(g):
    g.press('r', 6, 6); g.run(90); a = cb2(g)
    g.shot(OUT + '/lr_r_menu.png')
    g.press('b', 6, 6); g.run(150); b = cb2(g)
    return 'menu=%X back=%X %s' % (a, b, 'OK' if a != OW and b == OW else 'NG')
def lhold(g):
    g.hold('l'); g.run(40); a = cb2(g); g.hold('none'); g.run(90); b = cb2(g)
    return 'held=%X released=%X %s' % (a, b, 'OK' if a == OW and b != OW else 'NG')
def lsel(g):
    g.hold('l'); g.run(10); g.hold('l+select'); g.run(20); g.hold('none'); g.run(60)
    g.shot(OUT + '/lr_lsel.png'); return 'cb2=%X（チートの 入れ物が 出るか 写真で）' % cb2(g)
def la(g):
    g.hold('l'); g.run(10); g.hold('l+a'); g.run(8); g.hold('l'); g.run(8); g.hold('none'); g.run(90)
    return 'cb2=%X %s' % (cb2(g), 'OK' if cb2(g) == OW else 'NG')
def rstart(g):
    g.hold('r'); g.run(10); g.hold('r+start'); g.run(8); g.hold('r'); g.run(8); g.hold('none'); g.run(90)
    g.shot(OUT + '/lr_rstart.png'); return 'cb2=%X' % cb2(g)
def mode_la(g):
    sb2 = g.r32(0x30054D8); g.w8(sb2 + 0x13, 2)
    g.press('l', 6, 6); g.run(90); a = cb2(g)
    g.press('r', 6, 6); g.run(90); b = cb2(g)
    return 'L=%X R=%X %s' % (a, b, 'OK' if a == OW and b == OW else 'NG')
def mode_lr(g):
    sb2 = g.r32(0x30054D8); g.w8(sb2 + 0x13, 1)
    g.press('l', 6, 6); g.run(90); a = cb2(g)
    return 'L=%X %s' % (a, 'OK' if a == OW else 'NG')
def radar(g):
    sb1 = g.r32(0x30054DC); g.w16(sb1 + 0x1390 + 2 * (0x40E5 - 0x4000), 25)
    g.press('r', 6, 6); g.run(90); a = cb2(g)
    g.shot(OUT + '/lr_radar.png')
    return 'R(とうろく あり)=%X %s' % (a, 'OK' if a == OW else 'NG')
def walk(g):
    g.hold('right'); g.run(5); g.hold('right+l'); g.run(4); g.hold('right'); g.run(3); g.hold('none'); g.run(90)
    return 'cb2=%X %s' % (cb2(g), 'OK' if cb2(g) != OW else 'NG')
for n, f in [('l', lonly), ('r', ronly), ('lhold', lhold), ('lsel', lsel), ('la', la), ('rstart', rstart),
             ('mode_la', mode_la), ('mode_lr', mode_lr), ('radar', radar), ('walk', walk)]:
    case(n, f)
for n, r in res: print(n, r)

# てもちから つよさを見て もどる・はしりながら L
def summary(g):
    g.press('l', 6, 6); g.run(90)
    g.press('a', 6, 20); g.run(40); g.shot(OUT + '/lr_sum1.png')
    g.press('a', 6, 20); g.run(120); g.shot(OUT + '/lr_sum2.png')
    g.press('b', 6, 20); g.run(120); g.press('b', 6, 20); g.run(60)
    g.press('b', 6, 20); g.run(150)
    return 'cb2=%X %s' % (cb2(g), 'OK' if cb2(g) == OW else 'NG')
def run_l(g):
    g.hold('right+b'); g.run(6); g.hold('right+b+l'); g.run(5); g.hold('right+b'); g.run(4); g.hold('none'); g.run(90)
    return 'cb2=%X %s' % (cb2(g), 'OK' if cb2(g) != OW else 'NG')
res.clear()
for n, f in [('summary', summary), ('run_l', run_l)]:
    case(n, f)
for n, r in res: print(n, r)
