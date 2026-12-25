# 最終チェック E の直しの確かめ：ふたご 3 組（会話の話し手）と ナナシマの うきわガール（クラスの名前）
# JP_ROM=work/scratch/fixfe.gba FE_SS=... FE_SH=... FE_SAV=... python3 t_e.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f import *
T = [  # (名前, グループ, 番号, 人の x, y)
    ('kazusachi', 37, 45, 8, 68), ('yuiriko', 37, 48, 77, 5), ('momoe', 37, 48, 33, 13),
    ('nanako', 37, 48, 50, 11), ('mikamasa', 37, 54, 10, 44)]
only = sys.argv[1:] or [t[0] for t in T]
for name, grp, num, x, y in T:
    if name not in only: continue
    m = M('home', ('jp',), name)
    g = m.G['jp']
    setteam(m)
    m.warp(grp, num, x, y + 1, wait=200)
    m.keys('B B')
    L = layout(m, 'jp')
    occ = {(o['x'], o['y']) for o in objs_live(m, 'jp')}
    for dx, dy, face in ((0, 1, 'up'), (-1, 0, 'right'), (1, 0, 'left'), (0, -1, 'down')):
        if (x + dx, y + dy) not in occ and passable(L, x + dx, y + dy): break
    m.warp(grp, num, x + dx, y + dy, wait=150)
    for rnd in range(2):
        g.press(face, 3, 10); g.run(10)
        for k in range(16):
            g.press('a', 6, 20); g.run(45); m.shot('%s_r%d' % (name, rnd))
            if not m.in_ow('jp') and k > 0:
                g.run(150)
                if not m.in_ow('jp'):
                    for j in range(40):
                        g.run(40); f = m.shot('%s_bt%d' % (name, rnd))
                        if j > 6: break
                    battle_loop(m, 'jp', name + '_btl', every=4)
                    g.run(200); break
        for k in range(4): g.press('b', 6, 20); g.run(30)
    m.flush('e_' + name, cols=4)
    m.close()
    print(name, 'done', flush=True)
