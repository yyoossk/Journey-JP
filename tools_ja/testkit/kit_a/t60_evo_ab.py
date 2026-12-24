# #60 進化で わざを 覚える「わすれさせますか？」で A と B を 同じ フレームに 押す（キットの scn_evoab.txt と 同じ 確かめ）
#   ステート evoyn（evo_yn.py で作る）から。jp＝直した ROM、base＝直す前
#   「はい」に カーソルを あわせて から A＋B。直す前：まっくら（フェードが 黒のまま、「あきらめますか？」の 文が 黒の 上）。直したあと：わざを えらぶ 画面
import sys, os, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from k import *
vers = tuple(os.environ.get('VERS', 'jp,base').split(','))
st = sys.argv[1] if len(sys.argv) > 1 else 'evoyn'
m = F.M(st, vers, 't60')
m.run(5)
for g in m.G.values(): g.press('up', 4, 16)      # #16 で「いいえ」からに なったので「はい」へ（直す前の ROM は もとから「はい」）
rows = [m.shot()]
for g in m.G.values(): g.press('a+b', 4, 0)
for i in range(6):
    m.run(40); rows.append(m.shot())
for k in 'A A A'.split():
    m.keys(k + ' W90'); rows.append(m.shot())
# 黒い 画面か（まんなかの 行の 画素）
from PIL import Image
for t, f in zip(vers, rows[6]):
    im = Image.open(f).convert('RGB'); px = [im.getpixel((x, 60)) for x in range(0, 240, 8)]
    print(t, 'まっくら' if all(p == (0, 0, 0) for p in px) else '見える', 'cb2=%X' % m.cb2(t))
pairs(rows, '/tmp/kita/t60_%s.png' % st)
m.close()
