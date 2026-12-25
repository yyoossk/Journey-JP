# マスタートレーナー 全員に 話しかけて みる（t_reach.py の 立ち位置へ ワープ → 向きを かえて A → 下の 窓が 出るか）
#   KITF_ROM=work/scratch/kv.gba python3 -I t_talk_all.py [はじめ おわり]   … J['place'] の 番号の はんい（並べて うごかす用）
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
import reach_ms as RM
from PIL import Image, ImageChops
J = json.load(open(os.path.join(RM.TOOLS, 'kit_f_master.json')))
W = RM.World(open(F.V['jp']['rom'], 'rb').read())
BY = RM.index(W.from_pallet())
a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, len(J['place']))
KEY = {(0, 1): 'D', (0, -1): 'U', (-1, 0): 'L', (1, 0): 'R'}
m = M('home', ('jp',), 'talk%d' % a)
g = m.G['jp']
bad = []
for i, p in enumerate(J['place'][a:b]):
    ob = [o for o in W.map(p['g'], p['n'])['objs'] if (o['x'], o['y']) == (p['x'], p['y']) and o['flag'] == RM.F_HIDE][0]
    t = RM.talk_from(BY, p['g'], p['n'], p['x'], p['y'], ob['elev'])
    tx, ty, how = t[0]
    m.load('home'); m.setflag(0x82C)
    m.warp(p['g'], p['n'], tx, ty, wait=200)
    for _ in range(20):                                   # 洞窟の 名前の 窓・フェードが おわるまで
        if m.in_ow('jp'): break
        g.run(30)
    g.run(120)
    live = [(o['x'], o['y']) for o in F.objs_live(m, 'jp')]
    k = KEY[(p['x'] - tx, p['y'] - ty)]
    g.press(F.KM[k], 2, 10); g.run(20)
    f0 = f'{JJP_SCR}/kitf/shots/_t%d_0.png' % a; g.shot(f0)
    g.press('a', 6, 20); g.run(70)
    f1 = f'{JJP_SCR}/kitf/shots/talk_%03d.png' % p['sp']; g.shot(f1)
    def df():
        i0, i1 = Image.open(f0).convert('L').crop((0, 112, 240, 160)), Image.open(f1).convert('L').crop((0, 112, 240, 160))
        return sum(1 for v in ImageChops.difference(i0, i1).getdata() if v > 40)
    diff = df()
    if diff <= 1500:                                      # もう いちど
        g.press('a', 6, 20); g.run(90); g.shot(f1); diff = df()
    here = (p['x'], p['y']) in live
    ok = diff > 1500 and here and m.loc()['jp'][:2] == (p['g'], p['n'])
    print('%3d %-32s (%3d,%3d) から(%3d,%3d)%s %s 窓の 変化 %5d 人%s' % (p['sp'], p['map'], p['x'], p['y'], tx, ty, how, 'OK' if ok else 'NG', diff, 'あり' if here else 'なし'), flush=True)
    if not ok: bad.append(p['sp'])
print('NG', bad)
