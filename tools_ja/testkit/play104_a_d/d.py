"""英語版 v1.0.4 と日本語版 jp104_a を同じ入力で並べる
python3 d.py IN OUTNAME "seq" [OUT]
IN: ステート名（work/scratch/play104_a/st/IN.en.ss と IN.jp.ss）、boot なら新しいゲーム（空のセーブ）
seq: U16 D16 L16 R16（押しっぱなしフレーム）, A B S Se Lb Rb（ボタン、A3 で3回）, W60（待つ）, . （画面をとる）
     a b ... （短押し 6/20 で待ち少なめ: a=A をすぐ）, Ax: A 押しのあと 30 待ち
出力 work/scratch/play104_a/s/OUTNAME.png（左 EN 右 JP、各ショット）と _OUTNAME_i_{en,jp}.png
"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image

D = f'{JJP_SCR}/play104_a/'
EN = f'{JJP_ROOT}/roms/journey_v104.gba'
JP = f'{JJP_SCR}/jp104_b.gba'
inp, name, seq = sys.argv[1], sys.argv[2], sys.argv[3].split()
out = sys.argv[4] if len(sys.argv) > 4 else None
if inp == 'boot':
    G = []
    for v, r in (('en', EN), ('jp', JP)):
        sv = D + 'st/new_%s.sav' % v
        if os.path.exists(sv): os.remove(sv)
        G.append(GBA(r, sav=sv))
else:
    G = [GBA(EN), GBA(JP)]
    G[0].load_state(D + 'st/%s.en.ss' % inp)
    G[1].load_state(D + 'st/%s.jp.ss' % inp)
for g in G: g.hold('none')
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
B = {'A': 'a', 'B': 'b', 'S': 'start', 'Se': 'select', 'Lb': 'l', 'Rb': 'r'}
pairs = []


def snap():
    i = len(pairs)
    fs = []
    for v, g in zip(('en', 'jp'), G):
        f = D + 'd/sh/_%s_%02d_%s.png' % (name, i, v)
        g.shot(f); fs.append(f)
    pairs.append(fs)


ALL = G
for s in seq:
    G = ALL
    if s[:2] in ('E:', 'J:'):
        G = [ALL[0]] if s[0] == 'E' else [ALL[1]]
        s = s[2:]
    if s == '.':
        G = ALL; snap(); continue
    k = s[:2] if s[:2] in B else s[0]
    n = s[len(k):]
    if k in M:
        n = int(n or 16)
        for g in G:
            g.hold(M[k]); g.run(n); g.hold('none'); g.run(8)
    elif k == 'W':
        for g in G: g.run(int(n))
    elif k in B:
        n = int(n or 1)
        for _ in range(n):
            for g in G:
                g.press(B[k], 6, 20); g.run(20)
    elif k == 'P':  # P<key>: 1回押して少し待つ（カーソル用）
        for g in G: g.press(M.get(n, B.get(n, n)), 6, 14)
    else:
        raise SystemExit('bad ' + s)
G = ALL
if not pairs: snap()
if out:
    os.makedirs(D + 'st', exist_ok=True)
    G[0].save_state(D + 'st/%s.en.ss' % out)
    G[1].save_state(D + 'st/%s.jp.ss' % out)
cols = 2
im = Image.new('RGB', (488 * cols, 164 * ((len(pairs) + cols - 1) // cols)), (60, 60, 60))
for i, (a, b) in enumerate(pairs):
    x, y = (i % cols) * 488, (i // cols) * 164
    im.paste(Image.open(a), (x, y)); im.paste(Image.open(b), (x + 242, y))
im.save(D + 'd/sh/%s.png' % name)
print('shots', len(pairs))
for g in G: g.close()
