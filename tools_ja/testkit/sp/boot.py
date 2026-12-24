# 電源を入れてから：タイトル → はじめから → 名前など（A をおしつづける）。あきを読んだら記録。画面を並べる
import sys, os
sys.path.insert(0,'/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
rom, free, tag = sys.argv[1:4]
g = GBA(rom)
if free != '-': g.rwatch(free)
shots = []
def snap():
    f = '/tmp/sp/rt/boot_%s_%02d.png' % (tag, len(shots)); g.shot(f); shots.append(f)
g.run(400); snap()
for i in range(70):
    k = 'START' if i < 3 else ('A' if i % 9 else 'DOWN')
    g.press(k, 6, 10); g.run(50)
    if i % 5 == 0: snap()
g.run(200); snap()
for k in ('UP', 'LEFT', 'DOWN', 'RIGHT'):
    g.hold(k); g.run(60); g.hold('none'); g.press('A', 6, 10); g.run(60); snap()
g.press('START', 6, 10); g.run(40); snap()
n = 0
if free != '-':
    n = g.rlog('/tmp/sp/rt/boot_%s.log' % tag)
im = Image.new('RGB', (240 * 6, 160 * ((len(shots) + 5) // 6)))
for i, f in enumerate(shots): im.paste(Image.open(f), (240 * (i % 6), 160 * (i // 6)))
im.save('/tmp/sp/rt/boot_%s.png' % tag)
print(tag, 'reads', n)
