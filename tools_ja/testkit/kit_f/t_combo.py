# L＝てもち・R＝バッグ（kit_d #10）と ニックネーム「しない」（kit_c #43）・むげんスプレーの SELECT（kit_c #20）を
# いっしょに つかって みる（ランニングシューズ＋つれあるきは testkit/kit_c/t_run.py、つかまえる ときは t_nick.py）
#   R → バッグ（だいじなもの）→ むげんスプレー → とうろく → B → SELECT（オン）→ SELECT（オフ）→ L・B → R・B → SELECT（オン）
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
m = M('home', ('jp',), 'combo')
g = m.G['jp']
F.setteam(m)
m.run(30)
m.additem(1014, 1)
j = g.r32(0x03000AD8)
g.w8(j + 0x63A, (g.r8(j + 0x63A) | 0x20) & ~0x40)           # ニックネーム しない・むげんスプレー オフ
bits = lambda: 'スプレー %d ニックネームしない %d フィールド %s' % ((g.r8(j + 0x63A) >> 6) & 1, (g.r8(j + 0x63A) >> 5) & 1, m.in_ow('jp'))
m.keys('Rb W200 . L W90 .')                                 # R で バッグ → ポケットを 左へ（だいじなもの）
for i in range(30): m.keys('U W12')
m.keys('W20 . A W60 . R W20 . A W60 .')                     # つかう／とうろく → とうろく
m.keys('B W150 .')
print('とうろく →', bits())
m.keys('E W60 . A W40 .'); print('SELECT →', bits())
m.keys('E W60 . A W40 .'); print('SELECT →', bits())
m.keys('Lb W90 . B W150 .'); print('L → B →', bits())
m.keys('Rb W90 . B W150 .'); print('R → B →', bits())
m.keys('E W60 . A W40 .'); print('SELECT →', bits())
m.flush('combo', 4)
