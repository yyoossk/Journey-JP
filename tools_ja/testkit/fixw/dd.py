"""python3 dd.py STATE NAME "seq" [JPROM]   EN/JP 並べ。STATE は /tmp/play104_a/st/X  のパス接頭"""
import sys, os
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
EN = '/home/claude/Journey-JP/roms/journey_v104.gba'
st, name, seq = sys.argv[1], sys.argv[2], sys.argv[3].split()
JP = sys.argv[4] if len(sys.argv) > 4 else '/tmp/fixw/cur.gba'
G = [GBA(EN), GBA(JP)]
G[0].load_state(st + '.en.ss'); G[1].load_state(st + '.jp.ss')
for g in G: g.hold('none')
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
B = {'A': 'a', 'B': 'b', 'S': 'start', 'Se': 'select', 'Lb': 'l', 'Rb': 'r'}
pairs = []
os.makedirs('/tmp/fixw/sh', exist_ok=True)
def snap():
    i = len(pairs); fs = []
    for v, g in zip(('en', 'jp'), G):
        f = '/tmp/fixw/sh/_%s_%02d_%s.png' % (name, i, v); g.shot(f); fs.append(f)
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
im.save('/tmp/fixw/sh/%s.png' % name)
print('shots', len(pairs))
for g in G: g.close()
