"""python3 dd.py STATE NAME "seq" [JPROM]   EN/JP 並べ。STATE は work/scratch/play104_a/st/X  のパス接頭"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
EN = f'{JJP_ROOT}/roms/journey_v104.gba'
st, name, seq = sys.argv[1], sys.argv[2], sys.argv[3].split()
JP = sys.argv[4] if len(sys.argv) > 4 else f'{JJP_SCR}/fixw/cur.gba'
G = [GBA(EN), GBA(JP)]
G[0].load_state(st + '.en.ss'); G[1].load_state(st + '.jp.ss')
for g in G: g.hold('none')
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
B = {'A': 'a', 'B': 'b', 'S': 'start', 'Se': 'select', 'Lb': 'l', 'Rb': 'r'}
pairs = []
os.makedirs(f'{JJP_SCR}/fixw/sh', exist_ok=True)
def snap():
    i = len(pairs); fs = []
    for v, g in zip(('en', 'jp'), G):
        f = f'{JJP_SCR}/fixw/sh/_%s_%02d_%s.png' % (name, i, v); g.shot(f); fs.append(f)
    pairs.append(fs)
for s in seq:
    if s == '.': snap(); continue
    if s.startswith('SAVE:'):
        G[0].save_state(s[5:] + '.en.ss'); G[1].save_state(s[5:] + '.jp.ss'); continue
    k = s[:2] if s[:2] in B else s[0]
    n = s[len(k):]
    if k in M:
        n = int(n or 16)
        for g in G: g.hold(M[k]); g.run(n); g.hold('none'); g.run(8)
    elif k == 'W':
        for g in G: g.run(int(n))
    elif k in B:
        for _ in range(int(n or 1)):
            for g in G: g.press(B[k], 6, 20); g.run(20)
    elif k == 'P':
        for g in G: g.press(M.get(n, B.get(n, n)), 6, 14)
    else: raise SystemExit('bad ' + s)
if not pairs: snap()
cols = 2
im = Image.new('RGB', (488 * cols, 164 * ((len(pairs) + cols - 1) // cols)), (60, 60, 60))
for i, (a, b) in enumerate(pairs):
    x, y = (i % cols) * 488, (i // cols) * 164
    im.paste(Image.open(a), (x, y)); im.paste(Image.open(b), (x + 242, y))
im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
im.save(f'{JJP_SCR}/fixw/sh/%s.png' % name)
print('shots', len(pairs))
for g in G: g.close()
