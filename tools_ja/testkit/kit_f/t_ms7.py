# まける → てもちが もとどおり・めのまえが まっくらに ならない・しょうごう なし。メタモン（どりょくち）も
from k import *
m = M('home', ('jp',), 'ms7')
team = [(63, [94, 85, 0, 0], 0)] + F.TEAM[:3]
setteam_lv(m, 40, team)
m.setflag(0x82C)
m.warp(37, 1, 7, 31, wait=200)
m.keys('HL3 W20 A W60 A W60 A W60 A W60 A W60 A W60 A W30')
m.run(300)
g = m.G['jp']
for k in range(300):
    b2 = F.V['jp']['bmons']
    if g.r16(b2) and g.r16(b2 + 0x2A) > 1: g.w16(b2 + 0x2A, 1)
    g.press('a', 6, 20); g.run(30)
    if m.in_ow('jp') and k > 3:
        g.run(60)
        if m.in_ow('jp'): break
m.keys('.')
for i in range(4): m.keys('A W60 .')
print('after loss', m.loc(), 'party', g.r8(0x0203611C), 'hp0', g.r16(0x02036130 + 0x56), 'flag', m.getflag('jp', 0x101 + 63))
m.flush('ms7', 4)
