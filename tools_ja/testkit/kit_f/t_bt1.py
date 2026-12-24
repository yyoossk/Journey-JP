# バトルタワー：クチバの ふなのり → 船 → ロビー → 受付（レベル50 → ことわられる → オープン）
from k import *
m = M('home', ('jp',), 'bt1')
F.setteam(m)
m.setflag(0x82C)
m.warp(37, 5, 38, 45, wait=200)
m.keys('HL3 W20 .')
m.keys('A W60 . A W60 . A W40 .')   # yes
m.keys('A W80 . W200 . W200 . W200 .')
print(m.loc())
m.save('bt_lobby')
m.flush('bt1', 4)
