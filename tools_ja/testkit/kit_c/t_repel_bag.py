"""むげんスプレー（kit_c #20）を バッグで 見て、つかって オン／オフ。JRN+0x63A の bit6 を 見る。
   python3 t_repel_bag.py   … ステート kc_repel_on（オンに した あと、フィールド）を つくる"""
from lib import *
m = M('home', ('jp',), 'rb')
g = m.G['jp']
m.run(30)
m.additem(1014, 1)
j = g.r32(0x03000AD8)
fs = []
fs += m.keys('S W40 D W20 D W20 A W90 W200 .')
fs += m.keys('L W60 .')
for i in range(30):
    fs += m.keys('U W12')
    # いちばん上（むげんスプレーは さいご なので 上へ 1 つ で さいごに まわる）
fs += m.keys('W20 .')
print('はじめ %02X' % g.r8(j + 0x63A))
fs += m.keys('A W30 . A W60 . W60 .')
print('1 回め %02X' % g.r8(j + 0x63A))
fs += m.keys('A W60 . B W30 .')
fs += m.keys('A W30 . A W60 . W60 .')
print('2 回め %02X' % g.r8(j + 0x63A))
fs += m.keys('A W60 . B W30 .')
fs += m.keys('A W30 . A W60 . W60 .')
print('3 回め %02X' % g.r8(j + 0x63A))
fs += m.keys('A W60 . B W60 . B W60 . B W60 .')
m.save('kc_repel_on')
sheet([x[0] for x in fs], '/tmp/kc/rb.png', 4)
