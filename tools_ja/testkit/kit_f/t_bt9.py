# バトルタワー：ロビーに もどる ところ（v1.0.4 の 直し）。受付の 前（9, 7）で 右（受付）を むき、どの 向きにも 歩いて でられるか
#   python3 t_bt9.py 50|open win|lose:N|quit:N [はじめの れんしょう]
#   win ＝ 7 にん かちぬく、lose:N ＝ N せんめで まける、quit:N ＝ N せんめの あとで やめる
from k import *
import sys
lv, how = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
tag = 'bt9_%s_%s_%d' % (lv, how.replace(':', ''), start)
m = M('bt_lobby', ('jp',), tag)
g = m.G['jp']
VS = (0x40C7, 0x40C8, 0x40C9, 0x40CC, 0x40BD, 0x40BF)
m.setvar(0x40C7 if lv == '50' else 0x40C8, start)
if lv == '50': setteam_lv(m, 50)
# 船で ついた ところ（9, 13）から 歩いて 受付の 前へ
print('start', m.loc())
KN = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
def step(d):
    # 1 マス だけ 歩く（向きが ちがえば まず 向きを かえる）。うごけなければ そのまま
    p0 = m.loc()['jp'][2:]
    for i in range(3):
        g.hold(KN[d]); g.run(4); g.hold('none'); g.run(24)
        if m.loc()['jp'][2:] != p0: break
    return m.loc()['jp'][2:]
for i in range(6): step('U')
m.keys('HR3 W20 .')
print('front', m.loc())
m.keys('A W60 A W60 A W60 A W60')
m.keys(('D W20 ' if lv == 'open' else '') + 'A W60')
m.keys('A W100')
m.keys('A W30 A W40 D W20 A W30 A W40 D W20 A W30 A W40 S W60 A W60')
for i in range(4): m.keys('W100')
print('room', m.loc())
kind, n = (how.split(':') + ['7'])[:2]
n = int(n)
BM = F.V['jp']['bmons']
def lose():
    for k in range(400):
        for sl in (0, 2):
            b2 = BM + 0x8c * sl
            if g.r16(b2) and g.r16(b2 + 0x2A) > 1: g.w16(b2 + 0x2A, 1)
        for e in (1, 3):
            b2 = BM + 0x8c * e
            mh = g.r16(b2 + 0x2E)
            if g.r16(b2) and mh: g.w16(b2 + 0x2A, mh)
        g.press('a', 6, 20); g.run(30)
        if m.in_ow('jp') and k > 3:
            g.run(60)
            if m.in_ow('jp'): break
for b in range(7):
    m.keys('A W40'); m.run(200)
    if kind == 'lose' and b + 1 == n:
        # てもちの 3 びきを たおれさせる
        for s_ in (1, 2): g.w16(0x02036130 + 100 * s_ + 0x56, 0)
        lose(); break
    F.battle_loop(m, 'jp', tag + 'b%d' % b, every=500)
    if b == 6: break
    if kind == 'quit' and b + 1 == n:
        m.keys('A W40 A W40 . D W20 A W60 . A W40 . A W60 .')
        break
    m.keys('A W40 A W40 A W60')
for i in range(12): m.keys('B W50')
m.keys('.')
o = F.V['jp']['obj']
face = g.r8(o + 0x18) & 0xF
print('back', m.loc(), 'face', face, 'vars', [m.getvar('jp', v) for v in VS], 'party', g.r8(0x0203611C), 'dojo', g.r16(DOJO))
ok = m.loc()['jp'] == (31, 0, 9, 7) and face == 4
# 歩いて でられるか：左右は カウンター、上は 通路、下は ロビーの ゆか
path = [('L', (9, 7)), ('R', (9, 7)), ('U', (9, 6)), ('D', (9, 7)), ('D', (9, 8)), ('D', (9, 9)), ('D', (9, 10)),
        ('D', (9, 11)), ('L', (8, 11)), ('R', (9, 11)), ('R', (10, 11)), ('D', (10, 12)), ('D', (10, 13))]
for k_, want in path:
    got = step(k_)
    if got != want: ok = False; print('  walk', k_, 'want', want, 'got', got)
m.keys('.')
print('RESULT', tag, 'OK' if ok else 'NG')
m.flush(tag, 4)
