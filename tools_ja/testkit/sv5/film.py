import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from PIL import Image
import sys
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_TK}/sv5'+__import__('os').environ.get('SAV','tb.sav')); g.load_state(sys.argv[1]); g.run(2)
for k in sys.argv[2].split(','):
    if k: g.press(k,4,0)
step=int(sys.argv[3]); N=12
w=Image.new('RGB',(240*4,160*3))
for i in range(N):
    g.run(step); g.shot(f'{JJP_SCR}/sv5/_f.png'); w.paste(Image.open(f'{JJP_SCR}/sv5/_f.png'),((i%4)*240,(i//4)*160))
w.save(sys.argv[4]); g.save_state(f'{JJP_SCR}/sv5/film.ss')
