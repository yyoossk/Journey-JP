# サバイバル道場：N かい かって「やめる」／N かい かって つぎで まける ときの おわりの 文・ほうび・きろくの 画面
#   KITF_ROM=ROM python3 t_dojo_quit.py タグ N quit|lose
#   （orig_fixes 2：0x2AF が VAR_RESULT を 書かず「やめると いつも 1れんしょう」を 直したかの 確かめ）
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
tag, N, how = sys.argv[1], int(sys.argv[2]), sys.argv[3]
name = 'dq_%s_%d%s' % (tag, N, how)
m = M('map_saf48_2', ('jp',), name)
F.setteam(m)
m.warp(48, 2, 6, 6, wait=150)
g = m.G['jp']; g.press('up', 3, 10); g.run(20)
m.keys('A W60 A W60 A W60 A W60 A W60')
m.keys('A W80 A W80 A W80')
m.keys('A W40 D W20 A W30 A W40 D W20 A W30 A W40')
m.keys('S W60 A W60 A W80 A W80')
for i in range(4): m.keys('W80')
BM = F.V['jp']['bmons']


def lose_loop(maxp=400):
    """じぶんの HP を 1 に し、わざを はねる（150）に して まける"""
    for k in range(maxp):
        for sl in (0, 2):
            b2 = BM + 0x8c * sl
            if g.r16(b2):
                if g.r16(b2 + 0x2A) > 1: g.w16(b2 + 0x2A, 1)
                for j in range(4): g.w16(b2 + 0xC + 2 * j, 150)
        for s in range(1, 6):                    # ひかえは HP 0（ひんし）に して 1 ぴきめが たおれたら まけ
            a = F.V['jp']['party'] + 100 * s + 0x56
            if g.r16(a): g.w16(a, 0)
        g.press('a', 6, 20); g.run(30)
        if k % 10 == 0: m.shot(name + '_lose')
        if m.in_ow('jp') and k > 3:
            g.run(60)
            if m.in_ow('jp'): return k
    return -1


for r_ in range(N + (1 if how == 'lose' else 0)):
    if r_ == N:
        print('まけ', lose_loop())
        break
    F.battle_loop(m, 'jp', name + '_b%d' % r_, every=1000)
    m.keys('A W60 A W60')                               # おみごと！ → かいふく → つづけますか？
    m.keys('. A W60 .' if r_ < N - 1 or how == 'lose' else '. D W20 . A W60')
print('streak', g.r16(DOJO + 4), 'VAR_RESULT(前)', g.r16(0x02004832))
if how == 'quit': m.keys('. A W60')                  # ここで ちょうせんを おわりに しますか？ → はい
for i in range(10): m.keys('. B W70')               # のこりの 文は B で おくる（おわったあと 道場の 人に また 話しかけない）
m.keys('.')
print('VAR_RESULT', g.r16(0x02004832), 'VAR_8004', g.r16(0x02004842), 'in_ow', m.in_ow('jp'), m.loc())
m.keys('A W60 A W60 A W60 . D W20 D W20 . A W100 .')       # 道場の 人 →「きろく」（special 0x2B3）
m.keys('A W60 .')
m.flush(name, 4)
