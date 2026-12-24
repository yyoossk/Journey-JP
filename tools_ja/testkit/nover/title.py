"""タイトル画面と その あとの メニューを 英語版と ならべる：python3 title.py JPROM ENROM 出す.png [セーブ]
（右下の 版（英語版 v1.0.4 は「V1.0.4」）が 日本語版で 消えているかを見る）"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'harness'))
from gba import GBA
from PIL import Image

jp, en, out = sys.argv[1:4]
sav = sys.argv[4] if len(sys.argv) > 4 else None
rows = []
for rom in (en, jp):
    g = GBA(rom, sav)
    ims = []
    for k, (act, n) in enumerate([(None, 900), (None, 300), ('START', 120), (None, 120), ('A', 200)]):
        if act:
            g.press(act)
        g.run(n)
        p = '/tmp/_nover_t_%d_%d.png' % (os.getpid(), k)
        g.shot(p); ims.append(Image.open(p).copy())
    g.close()
    rows.append(ims)
W, H = rows[0][0].size
sheet = Image.new('RGB', (W * 5, H * 2))
for y, ims in enumerate(rows):
    for x, im in enumerate(ims):
        sheet.paste(im, (x * W, y * H))
sheet.save(out)
