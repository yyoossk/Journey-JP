# サバイバル道場（Journey の もとの 機能。kit_f が special を 使いまわす）が 日本語版で 最後まで うごくか：
#   話す → ちょうせん → 3 びき えらぶ → たたかう（HP の 数字も 写す）→ おわって フィールドに もどる・てもちが もとどおり
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
m = M('map_saf48_2', ('jp',), 'dojofull')
F.setteam(m)
m.warp(48, 2, 6, 6, wait=150)                       # ヤマブキの かくとうどうじょう の 道場の 人（6, 5）の まえ
g = m.G['jp']; g.press('up', 3, 10); g.run(20)
m.keys('A W60 . A W60 . A W60 . A W60 . A W60 .')
m.keys('A W80 . A W80 . A W80 .')
m.keys('A W40 . D W20 A W30 A W40 . D W20 A W30 A W40 .')   # 3 びき えらぶ（1 ぴきめは もう えらぶ窓が ひらいている）
m.keys('S W60 . A W60 . A W80 . A W80 .')
for i in range(4): m.keys('W80 .')
print('たたかい', not m.in_ow('jp'), 'mode', g.r8(MODE), 'あいて Lv', [m.rd('jp', 0x02036130 + 600 + 100 * s, 0x58)[0x54] for s in range(3)])
for r_ in range(2):
    F.battle_loop(m, 'jp', 'dojofull_b%d' % r_, every=40)
    m.keys('. A W60 . A W60 .')                       # おみごと！ → ポケモンは かいふく → つづけますか？
    m.keys(('A W60 . A W60 .' if r_ == 0 else 'D W20 . A W60 .'))   # 1 かいめ はい・2 かいめ いいえ
for i in range(6): m.keys('A W60 .')
print('おわり', m.loc(), 'てもち', g.r8(0x0203611C), 'mode', g.r8(MODE), 'in_ow', m.in_ow('jp'))
m.flush('dojofull', 4)
