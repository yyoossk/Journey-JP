"""殿堂入りの 黒い画面の 最後の 2 行を見る：python3 hof.py ROM ステート（チャンピオンを たおした あと） 出す.png
（ステートは work/scratch/play104_c/ss/champ1.jp.ss など。A を おしつづけ、0x08183A70 の 2 行を書いたあとの画面を出す）"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'harness'))
from gba import GBA
from PIL import Image

rom, ss, out = sys.argv[1:4]
g = GBA(rom)
g.load_state(ss)
shots = []
for k in range(70):
    g.press('A'); g.run(110)
    p = f'{JJP_SCR}/_nover_hof_%02d.png' % k
    g.shot(p); shots.append(p)
g.close()
ims = [Image.open(p) for p in shots]
W, H = ims[0].size
sheet = Image.new('RGB', (W * 10, H * 7))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 10) * W, (i // 10) * H))
sheet.save(out)
