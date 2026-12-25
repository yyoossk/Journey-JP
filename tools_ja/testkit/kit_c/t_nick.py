"""つかまえた あとの ニックネーム（kit_c #43）の 確かめ。
   python3 t_nick.py ROM名 ステート 名前 [must] [full]
     must … ナズロックの「かならず つける」と 同じ 値を JRN に 入れる（0x8194844 が 1 を返す）
     full … てもちを 6 ひきに（つかまえた ポケモンは ボックスへ）
     three … てもちを 3 びきに（つかまえた ポケモンは てもちへ）
   ニックネームの 質問（trygivecaughtmonnick 0x82E986D）まで 来たか、戦いが 終わったか、つかまえた ポケモンの 行き先を 出す"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
ver, st, tag = sys.argv[1:4]
opts = sys.argv[4:]
m = M(st, (ver,), tag)
g = m.G[ver]
m.run(60)
j = g.r32(0x03000AD8)
if 'must' in opts:
    g.w8(j + 0x2E, 2); g.w8(j + 0x31, 0); g.w8(j + 9, 0)
    print('must', g.call(0x8194845))
if 'full' in opts:
    F.setteam(m, F.TEAM)
if 'three' in opts:
    F.setteam(m, F.TEAM[:3])
    for a in range(0x2036130 + 300, 0x2036130 + 600, 4): g.w32(a, 0)
cnt0 = g.r8(0x203611c)
m.script(b'\xB6' + struct.pack('<HBHHBH', 16, 5, 0, 0, 0, 0) + b'\xB7', press=True)
m.keys('W200 W200 A W60 W100 A W100 W100')
bm = 0x2002d4c + 0x8C
g.w16(bm + 0x2A, 1); g.w32(bm + 0x50, 3)
m.keys('Rb W10')
NICK = 0x82E986D
seen = set(); fs = []
for i in range(90):
    m.run(20)
    pc = g.r32(0x02002948)
    seen.add(pc)
    if pc == NICK:
        break
    if m.in_ow(ver):
        break
    if i % 3 == 2:
        g.press('a', 6, 20)
    if i % 2 == 1: fs += m.keys('.')
m.run(40)
fs += m.keys('.')
print(tag, 'ニックネームの質問', NICK in seen, 'フィールド', m.in_ow(ver), 'てもち', cnt0, '→', g.r8(0x203611c),
      'JRN+63A %02X' % g.r8(j + 0x63A))
sheet([x[0] for x in fs[-16:]], f'{JJP_SCR}/kc/%s.png' % tag, 4)
