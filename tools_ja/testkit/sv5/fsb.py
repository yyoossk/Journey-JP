import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
from boot import *
g=boot(f'{JJP_SCR}/sv5/full.gba',f'{JJP_SCR}/sv5/fs.sav','z')
for i in range(15): g.press('B'); g.run(40)
g.shot(f'{JJP_SCR}/sv5/fs3.png'); g.save_state(f'{JJP_SCR}/sv5/fs3.ss'); g.close()
