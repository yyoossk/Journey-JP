# 受付：オープンレベル → 3 びき えらぶ → たたかいの へや
from k import *
import sys
lv = sys.argv[1] if len(sys.argv) > 1 else 'open'
m = M('bt_lobby', ('jp',), 'bt2' + lv)
m.warp(31, 0, 11, 8, wait=120)
m.keys('HU3 W20')
m.keys('A W60 A W60 A W60 A W60')
m.keys(('D W20 ' if lv == 'open' else '') + 'A W60 .')
m.keys('A W100 .')           # 「3びき えらんで」→ えらぶ画面
m.keys('A W30 . A W40 . D W20 A W30 . A W40 . D W20 A W30 . A W40 . S W60 . A W60 .', every=False)
for i in range(4): m.keys('W100 .')
print(m.loc())
m.save('bt_room_' + lv)
m.flush('bt2' + lv, 4)
