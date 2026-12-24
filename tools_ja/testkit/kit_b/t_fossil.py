# かせきを わたして その場で ふっかつ するか（kb）／ 外に出るまで まつか（jb）。home2 から グレンの けんきゅうじょ（46-4）へ
#   python3 t_fossil.py [kb,jb]
from f import *
vers = tuple(sys.argv[1].split(',')) if len(sys.argv) > 1 else ('kb', 'jb')
m = M('home2', vers, 'fos')
m.warp(46, 4, 12, 4); m.keys('B B')
m.additem(165)          # かいのカセキ
for g in m.G.values(): g.press('up', 3, 10); g.run(10)
m.shot()
for i in range(22):
    m.keys('A W30 .')
for t in m.vers:
    print(t, '0x406A =', m.getvar(t, 0x406A), 'てもち', [p['species'] if isinstance(p, dict) else p for p in party_info(m, t)][:6] if 'party_info' in globals() else '')
m.flush('fossil', len(vers))
m.save('fos_after')
