"""マップの人・看板に順に話しかけて英語版と日本語版を並べる
python3 sweep.py IN 名前 [A の回数=6] [only=番号,番号]
→ work/scratch/play104_a/d/sh/<名前>_<種類><番号>.png（左 EN 右 JP）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, f'{JJP_SCR}/play104_a')
import nv; nv.ROMS['jp']=f'{JJP_SCR}/jp104_b.gba'
_lo=nv.live_objs
nv.live_objs=lambda g: [o for o in _lo(g) if o[0]<250]
from PIL import Image

inp, name = sys.argv[1], sys.argv[2]
na = int(sys.argv[3]) if len(sys.argv) > 3 else 6
only = None
for a in sys.argv[4:]:
    if a.startswith('only='): only = set(a[5:].split(','))
S = f'{JJP_SCR}/play104_a/d/sh/'
g0 = nv.open_g('jp', inp)
objs, warps, bgs = nv.events(g0)
g0.close()
targets = [('o%02d' % i, x, y) for i, (lid, x, y, sc, fl) in enumerate(objs) if sc]
targets += [('b%02d' % i, x, y) for i, (x, y, kind, sc) in enumerate(bgs) if kind == 0 and sc]
print(len(targets), targets)
for tag, x, y in targets:
    if only and tag not in only: continue
    shots = {}
    for v in ('en', 'jp'):
        g = nv.open_g(v, inp)
        w, h, M = nv.layout(g)
        if tag[0] == 'b':
            # 看板：下から読む（となりのマスから向く）
            ok = nv.face_talk(g, x, y, w, h, M)
        else:
            # 人：今いる場所（動く人もいる）
            cur = [p for lid, p in nv.live_objs(g) if lid == objs[int(tag[1:])][0]]
            tx, ty = cur[0] if cur else (x, y)
            ok = nv.face_talk(g, tx, ty, w, h, M)
        fs = []
        if ok:
            for k in range(na):
                g.press('a', 6, 20); g.run(70)
                f = S + '_%s_%s_%d_%s.png' % (name, tag, k, v)
                g.shot(f); fs.append(f)
            for _ in range(4): g.press('b', 6, 20); g.run(30)
        shots[v] = fs
        g.close()
    n = max(len(shots['en']), len(shots['jp']))
    if not n:
        print(tag, 'とどかない'); continue
    cols = 2
    im = Image.new('RGB', (488 * cols, 164 * ((n + cols - 1) // cols)), (60, 60, 60))
    for i in range(n):
        xx, yy = (i % cols) * 488, (i // cols) * 164
        for j, v in enumerate(('en', 'jp')):
            if i < len(shots[v]): im.paste(Image.open(shots[v][i]), (xx + 242 * j, yy))
    im.save(S + '%s_%s.png' % (name, tag))
    print(tag, (x, y), 'ok', len(shots['en']), len(shots['jp']))
