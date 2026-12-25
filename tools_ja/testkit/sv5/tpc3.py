import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
from PIL import Image
g=GBA(f'{JJP_SCR}/sv5/full.gba',sav=f'{JJP_SCR}/sv5/tb.sav'); g.load_state(f'{JJP_SCR}/sv5/tb_loaded.ss'); g.run(2)
g.call(0x82617c1, 2)
w=Image.new('RGB',(240*4,160*3))
for i in range(12):
    g.run(8 if i<6 else 40); g.shot(f'{JJP_SCR}/sv5/_t.png'); w.paste(Image.open(f'{JJP_SCR}/sv5/_t.png'),((i%4)*240,(i//4)*160)); print(i,hex(g.pc()))
w.save(f'{JJP_SCR}/sv5/tpc3.png')
