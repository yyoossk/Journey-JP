# #5 てもちの メニューの「わすれさせる」を jp（入れた ROM）と base（入れる前）で くらべる。新しい ゲーム（ng5）から
#   1. 4 ひき（わざ 4・4・1・タマゴ）の てもちの メニューの 項目（sPartyMenuInternal の actions）
#   2. キャタピーの「わすれさせる」→ はたく を えらぶ → はい → わざが 3 つに なるか（文を 画面で）
#   3. コラッタで わざを えらぶ 画面を B で やめる → かわらない、はい／いいえ で いいえ → かわらない
#   画面は work/scratch/kita/t5_*.png
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
import setup
from t16_learn import moves
PMI = 0x0203C27C
NAMES = {0: 'つよさをみる', 1: 'いれかえ', 2: 'やめる', 3: 'どうぐ', 4: 'ずかん', 16: 'わすれさせる', 29: 'ステへんこう', 30: 'しんか'}

def actions(g):
    p = g.r32(PMI); n = g.r8(p + 0x2B)
    return [NAMES.get(x, x) for x in g.read(p + 0x22, n)]

ok = True
m = F.M('ng5', ('jp', 'base'), 't5')
m.run(20); setup.forget(m)
m.keys('S W40 D W20 A W90')
rows = []
for slot in range(4):
    rows += m.keys('A W40 .')
    for t, g in m.G.items():
        a = actions(g); print('%s %d %s' % (t, slot, '・'.join(map(str, a))))
        want = ('わすれさせる' in a) == (t == 'jp' and slot < 2)
        ok &= want
    rows += m.keys('B W30 D W20')
pairs(rows, f'{JJP_SCR}/kita/t5_menu.png')
m.save('fg_party')      # てもちの 画面（4 ひき）
m.close()

def run(tag, ks, slot):
    m = F.M('fg_party', ('jp',), 't5' + tag)
    m.run(10)
    g = m.G['jp']; b = moves(g, slot)
    rows = m.keys(ks)
    a = moves(g, slot)
    m.close()
    sheet([r[0] for r in rows], f'{JJP_SCR}/kita/t5_%s.png' % tag, 4)
    return b, a

# 2. キャタピー（1 ぴきめ）：わすれさせる（やめる の 1 つ 上）→ はたく → はい
b, a = run('yes', 'U W20 U W20 U W20 U W20 U W20 U W20 U W20 U W20 A W40 U W20 U W20 . A W90 W60 . D W20 D W20 D W20 . A W30 W90 . A W60 . W150 . A W60 . A W60 .', 0)
print('はい', b, '→', a); ok &= a == [33, 81, 450, 0]
# 3. コラッタ（2 ひきめ）：B で やめる・いいえ
b, a = run('cancel', 'D W20 A W40 U W20 U W20 A W90 W60 . B W60 W90 . A W60 . A W60 .', 1)
print('やめる', b, '→', a); ok &= a == b
b, a = run('no', 'D W20 A W40 U W20 U W20 A W90 W60 A W30 W90 . D W20 . A W60 . A W60 . A W60 .', 1)
print('いいえ', b, '→', a); ok &= a == b
print('OK' if ok else 'NG')
