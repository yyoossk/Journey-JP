from k import *
m = M('home', ('jp',), 'ms2')
team = [(63, [94, 85, 0, 0], 0)] + F.TEAM[:3]
setteam_lv(m, 40, team)
m.setflag(0x82C)
m.warp(37, 1, 7, 31, wait=200)
m.keys('HL3 W20 A W60 A W60 A W60 A W60 . A W60 . A W60 .')
g = m.G['jp']
m.keys('A')
for i in range(12):
    m.run(15); m.keys('.')
    if i in (0, 3, 8):
        d = m.rd('jp', DOJO, 0x1AC)
        print('dojo', d[:16].hex(), 'mode', d[0x1AA], 'trainer', d[0xF8:0xF8+0x34].hex())
        print('mon', d[0x12C:0x12C+0x24].hex())
        print('party cnt', g.r8(0x0203611C), 'cb2 %X' % m.cb2('jp'))
m.flush('ms2', 4)
