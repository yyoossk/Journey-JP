"""むげんスプレー（kit_c #20）を もらう 所の 確かめ（画面で 見る）。python3 t_repel_get.py mom|mom_nodex|mom_again
   （新しい ゲームで はじめから もっている ことは t_repel_ng.py で 見る）
   mom … 1かいの ママの スクリプト（0x83A6B45）を 呼ぶ（ずかんを もっている ステート）
   mom_nodex … ずかんの フラグ（0x829）を 消して ママ（わたさない はず）
   mom_again … 1 回 もらった あとに もう一度 ママ（わたさない はず）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from lib import *
import sys
mode = sys.argv[1]
m = M('home', ('jp',), 'rg_' + mode)
g = m.G['jp']
m.run(30)

fs = []
print('ずかんの フラグ', m.getflag('jp', 0x829))
if mode.startswith('mom'):
    if mode == 'mom_nodex':
        m.setflag(0x829, 0)
    if mode == 'mom_again':
        m.script(b'\x44' + struct.pack('<HH', 1014, 1)); m.run(30); m.keys('B B')
    m.script(b'\x04' + struct.pack('<I', 0x83A6B45), press=True)
for i in range(16):
    fs += m.keys('W40 . A W20')
m.keys('B W30 B W30')
print(mode, f'画面: {JJP_SCR}/kc/rg_%s.png（もらったか・名前の窓）' % mode)
sheet([x[0] for x in fs], f'{JJP_SCR}/kc/rg_%s.png' % mode, 4)
