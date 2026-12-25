"""むげんスプレー（kit_c #20）：新しい ゲームで はじめから だいじなものに ある ことの 確かめ。
   KITF_ROM=work/scratch/rp.gba python3 t_repel_ng.py ng|bag|mom|mom_lack   （testkit/kit_f の k.py を 使う）
   ng       … ngm0（新しい ゲームの せってい）から はじめて、研究所で ずかんを もらう 所を 画面で 見る → ステート rpng5
   bag      … rpng5 で バッグの だいじなもの → むげんスプレーを 2 回 つかう（オン → オフ。JRN+0x63A の bit6）
   mom      … rpng5 で 1かいの ママ（もう もっているので わたさない はず）
   mom_lack … rpng5 で むげんスプレーを 消して ママ（わたす はず。ずかんは あって スプレーの ない セーブと 同じ）
   画面は work/scratch/kitf/shots/rp_<mode>.png"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, struct
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit_f'))
from k import *
from PIL import Image
mode = sys.argv[1]

if mode == 'ng':
    m = M('ngm0', ('jp',), 'rp_ng')
    g = m.G['jp']
    m.keys('D W10 D W10 D W10 D W10 R W20 . B W40 . A W40 .')
    for i in range(5): m.keys('Rb W40 .')
    m.keys('A W40 . D W20 . A W40 .')
    for i in range(12): m.keys('A*4 W20 .')
    for i in range(10):
        f = f'{JJP_SCR}/kitf/_red.png'; g.shot(f)
        im = Image.open(f).convert('RGB').crop((20, 20, 100, 100))
        if sum(1 for p in im.getdata() if p == (189, 57, 66)) > 20: break
        g.press('a', 6, 20); g.run(40)
    for s in ['D*4 A*6 W30', 'S A*12', 'S A*30', 'B*3 S'] + ['A W10 .'] * 30 + ['W60 .']:
        m.keys(s)
    print('ずかん', m.getflag('jp', 0x829), m.loc())
    m.save('rpng5')
    m.flush('rp_ng', 6)
    sys.exit()

m = M('rpng5', ('jp',), 'rp_' + mode)
g = m.G['jp']
m.run(30)
J = lambda: (g.r8(g.r32(0x03000AD8) + 0x63A) >> 6) & 1


def count():
    # checkitem 1014, n（n = 1, 2）→ 0x4001 に うつして 読む
    res = []
    for n in (1, 2):
        m.script(b'\x47' + struct.pack('<HH', 1014, n) + b'\x19\x01\x40\x0d\x80', press=True); m.run(20)
        res.append(m.getvar('jp', 0x4001))
    return res


print(mode, 'ずかん', m.getflag('jp', 0x829), 'スプレー オン', J(), 'もっている（1こ以上, 2こ以上）', count())
if mode == 'bag':
    m.keys('S W40 . D W20 D W20 A W90 W200 .')
    m.keys('L W60 .')
    for i in range(30): m.keys('U W12')
    m.keys('W20 .')
    for k in range(2):
        m.keys('A W30 . A W60 . W60 .')
        m.keys('A W60 . B W30 .')
    m.keys('B W60 . B W60 . B W60 .')
    print('2 回 つかった あと オン', J(), '（画面で オンにした → オフにした）')
if mode in ('mom', 'mom_lack'):
    if mode == 'mom_lack':
        m.script(b'\x45' + struct.pack('<HH', 1014, 1), press=True); m.run(20)
        print('けした あと', count())
    m.warp(38, 0, 8, 5, wait=150)
    g.press('up', 2, 10); g.run(20)
    for i in range(10): m.keys('A W50 .')
    m.keys('B W40 B W40')
    print('ママの あと（画面で：mom は カレーだけ、mom_lack は むげんスプレーを てに いれた）')
m.flush('rp_' + mode, 4)
