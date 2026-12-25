"""英語版（v1.0.4）と テスト版を 同じ操作で動かし、並べた画像を作る
  python3 seq.py 出力名 状態ファイル(英語版の .sav で起動) 'キー キー w60 …' [shot をとる番号,...]"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
sys.path.insert(0, f'{JJP_ROOT}/tools_ja/harness')
from gba import GBA
from PIL import Image
out, sav, keys = sys.argv[1], sys.argv[2], sys.argv[3].split()
roms = [f'{JJP_ROOT}/roms/journey_v104.gba', sys.argv[4] if len(sys.argv) > 4 else f'{JJP_SCR}/sumport/my_jp.gba']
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
            p = f'{JJP_SCR}/sumport/_%d_%d.png' % (len(shots), len(row)); g.shot(p); row.append(p); continue
        g.press(k, 6, 20); g.run(30)
    g.run(30)
    p = f'{JJP_SCR}/sumport/_%d_%d.png' % (len(shots), len(row)); g.shot(p); row.append(p)
    shots.append(row)
    g.close()
n = len(shots[0])
im = Image.new('RGB', (480 * 2, 320 * n))
for c, row in enumerate(shots):
    for i, p in enumerate(row):
        im.paste(Image.open(p).resize((480, 320)), (480 * c, 320 * i))
im.save(f'{JJP_TK}/sumport%s.png' % out)
