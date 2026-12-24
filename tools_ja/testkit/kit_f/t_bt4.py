# レベル50：Lv100 は ことわられる → Lv50 の てもちで はいれる・あいては 50。まけたら れんしょう 0
from k import *
m = M('bt_lobby', ('jp',), 'bt4')
m.setvar(0x40C7, 41)
m.warp(31, 0, 11, 8, wait=120); m.keys('HU3 W20')
m.keys('A W60 A W60 A W60 A W60 A W60 A W100')
m.keys('A W30 A W40 D W20 A W30 A W40 D W20 A W30 A W40 S W60 A W60 . A W60 .')   # ことわられて メニュー
setteam_lv(m, 50)
m.keys('A W60 . A W100 .')
m.keys('A W30 A W40 D W20 A W30 A W40 D W20 A W30 A W40 S W60 A W60 .')
for i in range(3): m.keys('W100 .')
print(m.loc())
m.keys('A W40'); m.run(200)
print('enemy lv', [m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54] for s in range(3)], 'wins', m.G['jp'].r16(DOJO + 4), 'mode', m.G['jp'].r8(MODE))
g = m.G['jp']
for k in range(200):
    for sl in (0, 2):
        b2 = F.V['jp']['bmons'] + 0x8c * sl
        if g.r16(b2): g.w16(b2 + 0x2A, 1)
    g.press('a', 6, 20); g.run(30)
    if m.in_ow('jp') and k > 3:
        g.run(60)
        if m.in_ow('jp'): break
m.keys('.')
for i in range(6): m.keys('A W60 .')
print(m.loc(), 'party', g.r8(0x0203611C), 'vars', [m.getvar('jp', v) for v in (0x40C7, 0x40C8, 0x40C9, 0x40CC, 0x40BD, 0x40BF)])
m.flush('bt4', 4)
