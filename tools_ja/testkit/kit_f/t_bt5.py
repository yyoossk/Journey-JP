from k import *
m = M('bt_lobby', ('jp',), 'bt5')
m.setvar(0x40C7, 41)
setteam_lv(m, 50)
m.warp(31, 0, 11, 8, wait=120); m.keys('HU3 W20')
m.keys('A W60 A W60 A W60 A W60 A W60 A W100')
m.keys('A W30 A W40 D W20 A W30 A W40 D W20 A W30 A W40 S W60 A W60')
for i in range(3): m.keys('W100')
m.save('bt_room_50')
m.keys('A W40'); m.run(300)
for s_ in (1, 2): m.G['jp'].w16(0x02036130 + 100 * s_ + 0x56, 0)
g = m.G['jp']
for k in range(400):
    for sl in (0, 2):
        b2 = F.V['jp']['bmons'] + 0x8c * sl
        if g.r16(b2) and g.r16(b2 + 0x2A) > 1: g.w16(b2 + 0x2A, 1)
    g.press('a', 6, 20); g.run(40)
    if k % 25 == 0: m.keys('.')
    if m.in_ow('jp') and k > 3:
        g.run(60)
        if m.in_ow('jp'): break
print(k)
for i in range(6): m.keys('A W60 .')
print(m.loc(), 'party', g.r8(0x0203611C), 'vars', [m.getvar('jp', v) for v in (0x40C7, 0x40C8, 0x40C9, 0x40CC, 0x40BD, 0x40BF)])
m.flush('bt5', 4)
