"""英語版（元パッチの ROM）と日本語版を同じ入力で動かして並べる
python3 cmp.py in.ss "入力" 出力名 [out.ss]
入力：U16 D16 L16 R16（押す長さ）、A B S（ボタン）、W60（待つ）、Lb Rb（L・R ボタン）、. で その時の画面をとる（ないときは毎手）
出力：/tmp/s/<出力名>.png（左が英語、右が日本語）、/tmp/s/<出力名>.txt（パレット・OAM のちがい）"""
import sys, struct
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image

EN = '/home/claude/Journey-JP/roms/journey.gba'
JP = '/home/claude/Journey-JP/work/journey_jp.gba'
st, seq, name = sys.argv[1], sys.argv[2].split(), sys.argv[3]
G = [GBA(EN), GBA(JP)]
for g in G:
    g.load_state(st)
M = {'U': 'up', 'D': 'down', 'L': 'left', 'R': 'right'}
B = {'A': 'a', 'B': 'b', 'S': 'start', 'Lb': 'l', 'Rb': 'r', 'Se': 'select'}
explicit = '.' in seq
pairs, rep = [], []


def snap(tag):
    ims = []
    for k, g in enumerate(G):
        f = '/tmp/s/_%s_%d_%d.png' % (name, len(pairs), k)
        g.shot(f)
        ims.append(f)
    p0, p1 = G[0].read(0x5000000, 0x400), G[1].read(0x5000000, 0x400)
    o0, o1 = G[0].read(0x7000000, 0x400), G[1].read(0x7000000, 0x400)
    bgp = sum(p0[i] != p1[i] for i in range(0x200))
    obp = sum(p0[i] != p1[i] for i in range(0x200, 0x400))
    oam = sum(o0[8 * i:8 * i + 6] != o1[8 * i:8 * i + 6] for i in range(128))
    rep.append('%3d %-8s パレット BG %3d OBJ %3d  OAM %3d' % (len(pairs), tag, bgp, obp, oam))
    pairs.append(ims)


for s in seq:
    if s == '.':
        snap('.')
        continue
    k, n = (s[:2], s[2:]) if s[:2] in B else (s[0], s[1:])
    n = int(n or (1 if k in B else 16))
    for g in G:
        if k in M:
            g.hold(M[k]); g.run(n); g.hold('none'); g.run(10)
        elif k == 'W':
            g.run(n)
        else:
            for _ in range(n):
                g.press(B[k], 6, 20); g.run(30)
    if not explicit:
        snap(s)
if len(sys.argv) > 4:
    G[1].save_state(sys.argv[4])
cols = 2
im = Image.new('RGB', (480 * cols + 8, 164 * ((len(pairs) + cols - 1) // cols)), (60, 60, 60))
for i, (a, b) in enumerate(pairs):
    x, y = (i % cols) * 488, (i // cols) * 164
    im.paste(Image.open(a), (x, y)); im.paste(Image.open(b), (x + 240, y))
im.save('/tmp/s/%s.png' % name)
open('/tmp/s/%s.txt' % name, 'w').write('\n'.join(rep) + '\n')
print('\n'.join(rep))
