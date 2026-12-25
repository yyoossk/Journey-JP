"""ふつうの むしよけが 切れた とき（kit_c #20）：むげんスプレーが オンなら「つかいますか？」を 出さない。
   python3 t_repel_off.py ROM名 on|off"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
ver, mode = sys.argv[1:3]
m = M('map_r11', (ver,), 'ro_%s_%s' % (ver, mode))
g = m.G[ver]
m.run(30)
m.additem(114, 3)
j = g.r32(0x03000AD8)
b = g.r8(j + 0x63A)
g.w8(j + 0x63A, (b | 0x40) if mode == 'on' else (b & ~0x40))
g.call(0x8139029, 0x4021, 1)
fs = m.keys('HL20 W40 . W60 . A W60 . A W60 .')
sheet([x[0] for x in fs], f'{JJP_SCR}/kc/ro_%s_%s.png' % (ver, mode), 4)
