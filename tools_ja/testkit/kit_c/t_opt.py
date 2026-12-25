"""ゲーム中の せってい（STARTメニュー → せってい）の 1ページめを 下まで 見て、「ニックネーム」を「しない」に して とじる。
   JRN+0x63A の bit5 を 見る。python3 t_opt.py jp base"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
vers = tuple(sys.argv[1:]) or ('jp',)
m = M('home', vers, 'opt')
m.run(120)
fs = []
fs += m.keys('S W40 U W20 A W90 .')
for i in range(15):
    fs += m.keys('D W8')
fs += m.keys('W10 .')
fs += m.keys('R W20 .')            # しない
fs += m.keys('D W10 . U W10 .')
fs += m.keys('B W60 . B W60 .')
for t, g in m.G.items():
    j = g.r32(0x03000AD8)
    print(t, 'JRN+63A = %02X' % g.r8(j + 0x63A))
m.save('kc_nickoff')
# もう一度 ひらいて 値が のこっているか（STARTメニューの カーソルは せってい の まま）
fs += m.keys('S W40 A W90')
for i in range(15):
    fs += m.keys('D W8')
fs += m.keys('W10 .')
fs += m.keys('L W20 .')            # する に もどす
fs += m.keys('B W60 B W60')
for t, g in m.G.items():
    j = g.r32(0x03000AD8)
    print(t, 'もどした JRN+63A = %02X' % g.r8(j + 0x63A))
sheet([x for r in fs for x in r], f'{JJP_SCR}/kc/opt.png', 4 * len(vers) if len(vers) > 1 else 4)
