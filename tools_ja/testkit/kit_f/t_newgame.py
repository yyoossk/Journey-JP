# 新しい ゲームの とおしの 確かめ（testkit/final_d の t_ng1〜t_ng5 と 同じ キー、ステートは ngm0 から）：
#   ng … せってい → はじめる → マサラの いえの まえ（ステート kvng5。ずかんは もう もっている）
#   battle … kvng5 から はじめての たたかい（かって フィールドへ）
#   mom … kvng5 から 1かいの ママに 話す（むげんスプレーは 新しい ゲームの ずかんと いっしょに もう もっているので
#         ママは わたさない。もっていない セーブで わたすのは testkit/kit_c/t_repel_ng.py mom_lack で 見る）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
from PIL import Image
step = sys.argv[1] if len(sys.argv) > 1 else 'all'
if step in ('all', 'ng'):
    m = M('ngm0', ('jp',), 'kvng')
    m.keys('D W10 D W10 D W10 D W10 R W20 . B W40 . A W40 .')
    for i in range(5): m.keys('Rb W40 .')
    m.keys('A W40 . D W20 . A W40 .')
    for i in range(12): m.keys('A*4 W20 .')
    g = m.G['jp']
    for i in range(10):
        f = f'{JJP_SCR}/kitf/_red.png'; g.shot(f)
        im = Image.open(f).convert('RGB').crop((20, 20, 100, 100))
        if sum(1 for p in im.getdata() if p == (189, 57, 66)) > 20: break
        g.press('a', 6, 20); g.run(40)
    m.keys('D*4 A*6 W30')
    m.keys('S A*12'); m.keys('S A*30'); m.keys('B*3 S A*30 W60 .')
    print('ng5', m.loc(), hex(m.cb2('jp')), 'てもち', g.r8(0x0203611C), 'ずかん', m.getflag('jp', 0x829))
    m.save('kvng5')
    m.flush('kvng', 4)
if step in ('all', 'battle'):
    # はじめての たたかい：1ばんどうろで 野生の ポッポと（てもちは さいしょの 1 ぴき）
    m = M('kvng5', ('jp',), 'kvngb')
    g = m.G['jp']
    m.warp(37, 19, 26, 6, wait=200)
    P = F.V['jp']['party']
    lv0 = g.r8(P + 0x54)
    # Journey の 野生は 見える ポケモン（さわると たたかい）なので、ここでは setwildbattle ポッポ Lv3 ; dowildbattle
    m.script(bytes([0xB6]) + struct.pack('<HBHHBH', 16, 3, 0, 0, 0, 0) + bytes([0xB7]))
    print('たたかい', not m.in_ow('jp'))
    m.run(200); m.keys('.')
    F.battle_loop(m, 'jp', 'kvngb_b', every=4)                    # あいての HP を 1 に して かつ（けいけんち・レベルアップの 文）
    for i in range(6): m.keys('A W50 .')
    m.keys('.')
    print('おわり', m.loc(), 'フィールド', m.in_ow('jp'), 'レベル', lv0, '→', g.r8(P + 0x54), 'HP', g.r16(P + 0x56), '/', g.r16(P + 0x58))
    m.flush('kvngb', 4)
if step in ('all', 'mom'):
    m = M('kvng5', ('jp',), 'kvngm')
    g = m.G['jp']
    m.warp(38, 0, 8, 5, wait=150)
    g.press('up', 2, 10); g.run(20)
    for i in range(10): m.keys('A W50 .')
    m.keys('B W40 Rb W200 . L W90 .')
    print('ママ', m.loc(), '（だいじなもの の 写真に むげんスプレー）')
    m.flush('kvngm', 4)
