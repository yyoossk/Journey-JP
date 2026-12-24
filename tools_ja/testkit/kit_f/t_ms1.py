# マスタートレーナー：トキワの ケーシィ マスター（6,31）。せんとうが ケーシィで しょうぶ → かつ → しょうごう
from k import *
m = M('home', ('jp',), 'ms1')
team = [(63, [94, 85, 0, 0], 0)] + F.TEAM[:3]
setteam_lv(m, 40, team)
m.setflag(0x82C)
m.warp(37, 1, 7, 31, wait=200)
print('objs', [(o['x'], o['y']) for o in F.objs_live(m, 'jp')])
m.keys('HL3 W20 . A W60 . A W60 . A W60 . A W60 . A W60 .')
m.run(200); m.keys('.')
print('enemy', [(m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54]) for s in range(2)], 'party', m.G['jp'].r8(0x0203611C))
m.run(300); m.keys('.'); print('enemy', [(m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54], struct.unpack_from('<H', m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58), 0)[0]) for s in range(2)], 'party', m.G['jp'].r8(0x0203611C)); F.battle_loop(m, 'jp', 'ms1b', every=3); m.keys('.')
for i in range(8): m.keys('A W60 .')
g = m.G['jp']
print('party', g.r8(0x0203611C), 'flag', m.getflag('jp', 0x101 + 63), 'hide', m.getflag('jp', 0x368))
m.save('ms_after')
m.flush('ms1', 4)
