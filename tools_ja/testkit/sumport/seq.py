"""英語版（v1.0.4）と テスト版を 同じ操作で動かし、並べた画像を作る
  python3 seq.py 出力名 状態ファイル(英語版の .sav で起動) 'キー キー w60 …' [shot をとる番号,...]"""
import sys
sys.path.insert(0, '/home/claude/Journey-JP/tools_ja/harness')
from gba import GBA
from PIL import Image
out, sav, keys = sys.argv[1], sys.argv[2], sys.argv[3].split()
roms = ['/home/claude/Journey-JP/roms/journey_v104.gba', sys.argv[4] if len(sys.argv) > 4 else '/tmp/sumport/my_jp.gba']
shots = []
for rom in roms:
    g = GBA(rom, sav)
    g.run(400)
    for i in range(6):
        g.press('A', 6, 30); g.run(90)
    g.run(100)
    g.press('B', 6, 30); g.run(60)
    row = []
    for k in keys:
        if k.startswith('w'):
            g.run(int(k[1:])); continue
        if k == 'S':
            p = '/tmp/sumport/_%d_%d.png' % (len(shots), len(row)); g.shot(p); row.append(p); continue
        g.press(k, 6, 20); g.run(30)
    g.run(30)
    p = '/tmp/sumport/_%d_%d.png' % (len(shots), len(row)); g.shot(p); row.append(p)
    shots.append(row)
    g.close()
n = len(shots[0])
im = Image.new('RGB', (480 * 2, 320 * n))
for c, row in enumerate(shots):
    for i, p in enumerate(row):
        im.paste(Image.open(p).resize((480, 320)), (480 * c, 320 * i))
im.save('/tmp/sumport/%s.png' % out)
