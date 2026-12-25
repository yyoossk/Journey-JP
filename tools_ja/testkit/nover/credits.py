"""スタッフロールの 終わりまで 画面を ならべる：python3 credits.py ROM ステート 出す.png [フレーム数] [さきに A を おす回数]
（ステートが チャンピオンを たおした あと（work/scratch/play104_c/ss/champ1.jp.ss）なら A を 70 回 おして 殿堂入りを すすめる）
（版を出す ページが ないかを見る。300 フレームごとに 1 まい）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'harness'))
from gba import GBA
from PIL import Image

rom, ss, out = sys.argv[1:4]
n = int(sys.argv[4]) if len(sys.argv) > 4 else 30000
pre = int(sys.argv[5]) if len(sys.argv) > 5 else 0
g = GBA(rom)
g.load_state(ss)
for k in range(pre):
    g.press('A'); g.run(110)
ims = []
for k in range(n // 300):
    g.run(300)
    p = f'{JJP_SCR}/_nover_cr_%03d.png' % k
    g.shot(p); ims.append(Image.open(p).copy())
g.close()
W, H = ims[0].size
cols = 10
sheet = Image.new('RGB', (W * cols, H * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * W, (i // cols) * H))
sheet.save(out)
