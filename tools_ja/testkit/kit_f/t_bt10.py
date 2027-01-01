# バトルタワー：v1.0.3 までに カウンターの うちがわ（11, 9）に とじこめられた データを たすけるか（ロビーに 入りなおすと 受付の 前へ）
#   python3 t_bt10.py
from k import *
m = M('bt_lobby', ('jp',), 'bt10')
g = m.G['jp']
res = []
for p in ((11, 9), (12, 9), (13, 9), (9, 13)):
    m.warp(31, 0, *p)
    m.keys('W120 .')
    res.append((p, m.loc()['jp']))
    print('warp', p, '->', m.loc())
ok = all(l[2:] == (9, 7) for p, l in res[:3]) and res[3][1][2:] == (9, 13)
print('RESULT bt10', 'OK' if ok else 'NG')
m.flush('bt10', 4)
